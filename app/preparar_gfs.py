"""Prepara y comprueba la entrada meteorológica de Qasa."""
import argparse
from datetime import datetime, timedelta
from pathlib import Path

from .gfs_forecast import get_gfs_forecast


def horas_con_contexto(times):
    horas = [datetime.strptime(str(t), "%Y%m%d%H") for t in times]
    if horas != sorted(set(horas)):
        raise ValueError("Se esperaban horas UTC únicas y ordenadas.")
    disponibles = set(horas)
    return [t for t in horas if all(t + timedelta(hours=i) in disponibles for i in (-2, -1, 1, 2))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inicio", type=datetime.fromisoformat, help="Primer día histórico (AAAA-MM-DD)")
    parser.add_argument("--fin", type=datetime.fromisoformat, help="Último día histórico (AAAA-MM-DD)")
    args = parser.parse_args()
    if args.fin and (not args.inicio or args.fin < args.inicio):
        parser.error("--fin requiere un inicio anterior o igual")
    cache = Path(__file__).parent / "salidas" / "gfs_actual_72h.npz"
    cache.parent.mkdir(parents=True, exist_ok=True)
    X, times = get_gfs_forecast(forecast_hours=74, past_hours=2,
                                start_date=args.inicio.date().isoformat() if args.inicio else None,
                                end_date=args.fin.date().isoformat() if args.fin else None,
                                cache_path=cache, cache_max_age_h=6)
    centros = horas_con_contexto(times)
    if not centros:
        raise ValueError("Faltan cinco horas consecutivas para formar una ventana del modelo.")
    print(f"Entrada GFS {X.shape}. {len(centros)} horas con contexto completo entre "
          f"{centros[0]:%Y-%m-%d %H} y {centros[-1]:%Y-%m-%d %H} UTC.")


if __name__ == "__main__":
    main()
