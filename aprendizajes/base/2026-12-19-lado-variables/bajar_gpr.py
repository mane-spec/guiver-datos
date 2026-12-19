"""Baja el índice diario de riesgo geopolítico (Caldara e Iacoviello, Fed) y lo deja en datos/gpr_diario.csv."""
import urllib.request, io, csv, sys
import pandas as pd
URL = "https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls"
req = urllib.request.Request(URL, headers={"User-Agent": "GuiverResearch-datos/1.0 (bot; estudio)"})
import os; os.makedirs("datos", exist_ok=True)
raw = urllib.request.urlopen(req, timeout=60).read()
df = pd.read_excel(io.BytesIO(raw))
print(df.columns.tolist()[:12]); print(df.tail(3))
fe = next(c for c in df.columns if str(c).lower() in ("date", "day"))
cols = [c for c in df.columns if str(c).upper() in ("GPRD", "GPRD_ACT", "GPRD_THREAT", "GPRD_MA7", "GPRD_MA30")]
out = df[[fe] + cols].copy(); out[fe] = pd.to_datetime(out[fe]).dt.strftime("%Y-%m-%d")
out.rename(columns={fe: "fecha"}).to_csv("datos/gpr_diario.csv", index=False)
print("ok", len(out))
