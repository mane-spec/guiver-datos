#!/usr/bin/env python3
"""Convierte el GPR diario (xls de Caldara-Iacoviello) a datos/GPRD.csv (fecha, GPRD)."""
import os, pandas as pd
AQUI = os.path.dirname(os.path.abspath(__file__)); p = os.path.join(AQUI, "datos", "gpr_daily.xls")
df = pd.read_excel(p)
col_f = [c for c in df.columns if str(c).lower() in ("date", "fecha")][0]
df = df[[col_f, "GPRD"]].dropna(); df[col_f] = pd.to_datetime(df[col_f]).dt.strftime("%Y-%m-%d")
df.columns = ["observation_date", "GPRD"]; df.to_csv(os.path.join(AQUI, "datos", "GPRD.csv"), index=False)
print("GPRD", len(df), df.iloc[0].tolist(), df.iloc[-1].tolist())
