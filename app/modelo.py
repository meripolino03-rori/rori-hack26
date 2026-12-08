"""
Unblur Vía · Carga del modelo entrenado en Kaggle y predicción a 3 km.

Usa los archivos que genera train/submission_notebook.ipynb:
models/modelo_s*.pt, models/stats.npz y models/config.json.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

from gfs_forecast import LATS as GFS_LATS, LONS as GFS_LONS

MODELS = Path(__file__).resolve().parent.parent / "models"
CFG_BASE = dict(w=64, lags=[2, 1, 0], terreno=False, dil=[], skip=False)


def windows(X, t, lags):
    ts = pd.to_datetime(pd.Series(t).astype(str), format="%Y%m%d%H")
    pos = {k: i for i, k in enumerate(ts)}
    out = np.empty((len(X), len(lags)) + X.shape[1:], np.float32)
    for i, k in enumerate(ts):
        for j, lag in enumerate(lags):
            idx = pos.get(k - pd.Timedelta(hours=lag))
            out[i, j] = X[idx] if idx is not None else X[i]
    return out


def _suavizar(a, k):
    p = k // 2; ap = np.pad(a, p, mode="edge"); out = np.zeros_like(a, dtype=np.float64)
    for i in range(k):
        for j in range(k):
            out += ap[i:i + a.shape[0], j:j + a.shape[1]]
    return out / (k * k)


def rasgos_terreno(dem, lat, lon):
    gy, gx = np.gradient(dem, 3000.0)
    pend = np.hypot(gx, gy); asp = np.arctan2(gy, gx)
    rel9, rel3 = dem - _suavizar(dem, 9), dem - _suavizar(dem, 3)
    LAT, LON = np.meshgrid(lat, lon, indexing="ij")
    f = [pend, np.sin(asp) * pend, np.cos(asp) * pend, rel9, rel3, LAT, LON]
    return np.stack([(a - a.mean()) / (a.std() + 1e-6) for a in f]).astype(np.float32)


class Bloque(nn.Module):
    def __init__(self, w, d):
        super().__init__()
        self.c1 = nn.Conv2d(w, w, 3, padding=d, dilation=d); self.c2 = nn.Conv2d(w, w, 1)

    def forward(self, x):
        return x + self.c2(F.gelu(self.c1(F.gelu(x))))


class Net(nn.Module):
    """Misma arquitectura que el notebook de entrenamiento."""

    def __init__(self, cfg, grid, dem, terreno):
        super().__init__()
        self.cfg, self.grid, self.dem, self.terreno = cfg, grid, dem, terreno
        w, n_lag = cfg["w"], len(cfg["lags"])
        self.enc = nn.Sequential(nn.Conv2d(4 * n_lag + 2, w, 3, padding=1), nn.GELU(), nn.Conv2d(w, w, 3, padding=1), nn.GELU())
        self.static = nn.Parameter(torch.zeros(1, 8, 70, 35))
        n_fino = w + 1 + 8 + (terreno.shape[1] if cfg["terreno"] else 0) + (4 if cfg["skip"] else 0)
        self.entrada = nn.Conv2d(n_fino, w, 3, padding=1)
        self.cuerpo = nn.Sequential(*[Bloque(w, d) for d in cfg["dil"]])
        self.cabeza = nn.Sequential(nn.GELU(), nn.Conv2d(w, w, 3, padding=1), nn.GELU(), nn.Conv2d(w, 4, 1))

    def forward(self, x, h):
        B, L = x.shape[0], x.shape[1]
        xt = x[:, self.cfg["lags"].index(0)].permute(0, 3, 1, 2)
        x = x.permute(0, 1, 4, 2, 3).reshape(B, 4 * L, 17, 13)
        ang = 2 * np.pi * h / 24
        hh = torch.stack([torch.sin(ang), torch.cos(ang)], 1)[..., None, None].expand(B, 2, 17, 13)
        g = self.grid.expand(B, -1, -1, -1)
        f = F.grid_sample(self.enc(torch.cat([x, hh], 1)), g, align_corners=True)
        partes = [f, self.dem.expand(B, -1, -1, -1), self.static.expand(B, -1, -1, -1)]
        if self.cfg["terreno"]:
            partes.append(self.terreno.expand(B, -1, -1, -1))
        if self.cfg["skip"]:
            partes.append(F.grid_sample(xt, g, align_corners=True))
        return self.cabeza(self.cuerpo(self.entrada(torch.cat(partes, 1)))).permute(0, 2, 3, 1)


class _Ensamble:
    """Modelos de una carpeta (config.json, stats.npz, modelo_s*.pt)."""

    def __init__(self, carpeta, grid, dem_t, terreno):
        conf = json.loads((carpeta / "config.json").read_text()) if (carpeta / "config.json").exists() else {}
        self.cfg = {**CFG_BASE, **conf.get("cfg", {})}
        s = np.load(carpeta / "stats.npz")
        self.mu, self.sd = s["mu_x"], s["sd_x"]
        self.clim, self.asd = torch.tensor(s["clim"]), torch.tensor(s["anom_sd"])
        self.grid = grid
        rutas = sorted(carpeta.glob("modelo_s*.pt"))
        if not rutas:
            raise FileNotFoundError(f"No hay pesos en {carpeta}")
        self.modelos = []
        for p in rutas:
            m = Net(self.cfg, grid, dem_t, terreno)
            m.load_state_dict(_compatible(torch.load(p, map_location="cpu")))
            m.eval()
            self.modelos.append(m)

    def _base(self, Wb, h):
        if self.cfg.get("ancla") == "gfs":
            xt = torch.tensor(Wb[:, self.cfg["lags"].index(0)], dtype=torch.float32).permute(0, 3, 1, 2)
            return F.grid_sample(xt, self.grid.expand(len(Wb), -1, -1, -1), align_corners=True).permute(0, 2, 3, 1)
        return self.clim[h]

    def predecir(self, X, times, bs=64):
        W = windows(X, times, self.cfg["lags"])
        out = []
        with torch.no_grad():
            for i in range(0, len(W), bs):
                x = torch.tensor((W[i:i + bs] - self.mu) / self.sd, dtype=torch.float32)
                h = torch.tensor([int(t[-2:]) for t in times[i:i + bs]])
                b0 = self._base(W[i:i + bs], h)
                out.append(torch.stack([b0 + m(x, h.float()) * self.asd for m in self.modelos]).mean(0).numpy())
        return np.concatenate(out)


class Modelo:
    """Modelo entrenado en Kaggle. Si existe models/mezcla.json, combina models/gfs y models/clim."""

    def __init__(self, static):
        glat, glon = static["gfs_lats"], static["gfs_lons"]
        wlat, wlon = static["wrf_lats"], static["wrf_lons"]
        LAT, LON = np.meshgrid(wlat, wlon, indexing="ij")
        gy = (LAT - glat[0]) / (glat[-1] - glat[0]) * 2 - 1
        gx = (LON - glon[0]) / (glon[-1] - glon[0]) * 2 - 1
        grid = torch.tensor(np.stack([gx, gy], -1)[None], dtype=torch.float32)
        dem = static["dem"]
        dem_t = torch.tensor((dem - dem.mean()) / dem.std(), dtype=torch.float32)[None, None]
        terreno = torch.tensor(rasgos_terreno(dem, wlat, wlon))[None]
        mezcla = MODELS / "mezcla.json"
        if mezcla.exists():
            m = json.loads(mezcla.read_text())
            w = np.asarray(m["peso_gfs"], dtype=np.float32)   # un peso o uno por variable (RH, T, U, V)
            self.partes = [(w, _Ensamble(MODELS / "gfs", grid, dem_t, terreno)),
                           (1 - w, _Ensamble(MODELS / "clim", grid, dem_t, terreno))]
        else:
            self.partes = [(1.0, _Ensamble(MODELS, grid, dem_t, terreno))]

    def predecir(self, X, times, bs=64):
        """X: (N, 17, 13, 4) GFS en unidades físicas y times en UTC. Devuelve (N, 70, 35, 4), fila 0 = sur."""
        times = np.asarray(times).astype(str)
        Y = sum(w * e.predecir(X, times, bs) for w, e in self.partes)
        Y[..., 0] = Y[..., 0].clip(0, 100)
        return Y


def _compatible(sd):
    """Adapta pesos de la arquitectura del starter (dec.*) a la actual (entrada/cabeza)."""
    if not any(k.startswith("dec.") for k in sd):
        return sd
    mapa = {"dec.0": "entrada", "dec.2": "cabeza.1", "dec.4": "cabeza.3"}
    return {next((v + k[len(p):] for p, v in mapa.items() if k.startswith(p + ".")), k): t for k, t in sd.items()}


def gfs_a_3km(Xt, static):
    """Interpolación bilineal del GFS a la grilla de 3 km, sin corrección (cómo lo ve el GFS)."""
    wrf_lats, wrf_lons = static["wrf_lats"], static["wrf_lons"]
    lat_g = GFS_LATS[::-1]
    Xs = Xt[:, ::-1]
    fi = np.interp(wrf_lats, lat_g, np.arange(len(lat_g)))
    fj = np.interp(wrf_lons, GFS_LONS, np.arange(len(GFS_LONS)))
    i0 = np.clip(np.floor(fi).astype(int), 0, len(lat_g) - 2); di = (fi - i0)[None, :, None, None]
    j0 = np.clip(np.floor(fj).astype(int), 0, len(GFS_LONS) - 2); dj = (fj - j0)[None, None, :, None]
    A = Xs[:, i0][:, :, j0]; B = Xs[:, i0][:, :, j0 + 1]
    C = Xs[:, i0 + 1][:, :, j0]; D = Xs[:, i0 + 1][:, :, j0 + 1]
    return ((A * (1 - dj) + B * dj) * (1 - di) + (C * (1 - dj) + D * dj) * di).astype(np.float32)
