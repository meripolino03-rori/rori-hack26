"""
Unblur Vía · Carga del modelo entrenado en Kaggle y predicción a 3 km.

Usa los mismos archivos que genera train/submission_notebook.ipynb:
models/modelo_s*.pt, models/stats.npz.
"""
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from gfs_forecast import LATS as GFS_LATS, LONS as GFS_LONS

MODELS = Path(__file__).resolve().parent.parent / "models"


class Net(nn.Module):
    def __init__(self, grid, dem, w=64):
        super().__init__()
        self.register_buffer("grid", grid)
        self.register_buffer("dem", dem)
        self.enc = nn.Sequential(nn.Conv2d(14, w, 3, padding=1), nn.GELU(), nn.Conv2d(w, w, 3, padding=1), nn.GELU())
        self.static = nn.Parameter(torch.zeros(1, 8, 70, 35))
        self.dec = nn.Sequential(
            nn.Conv2d(w + 9, w, 3, padding=1), nn.GELU(),
            nn.Conv2d(w, w, 3, padding=1), nn.GELU(),
            nn.Conv2d(w, 4, 1))

    def forward(self, x, h):
        B = x.shape[0]
        x = x.permute(0, 1, 4, 2, 3).reshape(B, 12, 17, 13)
        ang = 2 * np.pi * h / 24
        hh = torch.stack([torch.sin(ang), torch.cos(ang)], 1)[..., None, None].expand(B, 2, 17, 13)
        f = self.enc(torch.cat([x, hh], 1))
        f = F.grid_sample(f, self.grid.expand(B, -1, -1, -1), align_corners=True)
        f = torch.cat([f, self.dem.expand(B, -1, -1, -1), self.static.expand(B, -1, -1, -1)], 1)
        return self.dec(f).permute(0, 2, 3, 1)


class Modelo:
    """Ensamble de los modelos guardados en models/."""

    def __init__(self, static):
        glat, glon = static["gfs_lats"], static["gfs_lons"]
        LAT, LON = np.meshgrid(static["wrf_lats"], static["wrf_lons"], indexing="ij")
        gy = (LAT - glat[0]) / (glat[-1] - glat[0]) * 2 - 1
        gx = (LON - glon[0]) / (glon[-1] - glon[0]) * 2 - 1
        grid = torch.tensor(np.stack([gx, gy], -1)[None], dtype=torch.float32)
        dem = static["dem"]
        dem_t = torch.tensor((dem - dem.mean()) / dem.std(), dtype=torch.float32)[None, None]

        s = np.load(MODELS / "stats.npz")
        self.mu, self.sd = s["mu_x"], s["sd_x"]
        self.clim, self.asd = torch.tensor(s["clim"]), torch.tensor(s["anom_sd"])
        rutas = sorted(MODELS.glob("modelo_s*.pt"))
        if not rutas:
            raise FileNotFoundError(f"No hay pesos en {MODELS}")
        self.modelos = []
        for p in rutas:
            m = Net(grid, dem_t)
            estado = torch.load(p, map_location="cpu")
            res = m.load_state_dict(estado, strict=False)
            assert not res.unexpected_keys and set(res.missing_keys) <= {"grid", "dem"}, res
            m.eval()
            self.modelos.append(m)

    def predecir(self, Xw, times, bs=64):
        """Xw: (N, 3, 17, 13, 4) en unidades físicas. Devuelve (N, 70, 35, 4), fila 0 = sur."""
        out = []
        with torch.no_grad():
            for i in range(0, len(Xw), bs):
                x = torch.tensor((Xw[i:i + bs] - self.mu) / self.sd, dtype=torch.float32)
                h = torch.tensor([int(str(t)[-2:]) for t in times[i:i + bs]])
                p = torch.stack([self.clim[h] + m(x, h.float()) * self.asd for m in self.modelos]).mean(0)
                out.append(p.numpy())
        Y = np.concatenate(out)
        Y[..., 0] = Y[..., 0].clip(0, 100)
        return Y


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
