#!/usr/bin/env bash
# P-055 · mueve la marca «vigente» al último commit de main SOLO si su sistema
# (sistema/, aprendizajes/ y el workflow que los comprueba) es idéntico al de un
# commit ya comprobado. Así «vigente» lleva también el paquete de datos semanal.
#   mover_vigente.sh            → referencia = la «vigente» actual (datos.yml, reparar.yml)
#   mover_vigente.sh <SHA>      → referencia = <SHA> recién comprobado (sistema.yml);
#                                 si main tiene otro sistema, se etiqueta <SHA> (como antes)
# Nunca hace fallar el workflow: ante cualquier duda, no mueve nada.
set -u
RUTAS="sistema aprendizajes .github/workflows/sistema.yml"
REF="${1:-}"
git fetch -q --depth=1 origin main || { echo "vigente: no se pudo leer main; no se mueve"; exit 0; }
MAIN=$(git rev-parse FETCH_HEAD)
if [ -z "$REF" ]; then
  git fetch -q --depth=1 origin +refs/tags/vigente:refs/tags/vigente || { echo "vigente: no existe; no se mueve"; exit 0; }
  REF=$(git rev-parse 'vigente^{commit}')
  OTRO=""
else
  OTRO="$REF"
fi
if git diff --quiet "$REF" "$MAIN" -- $RUTAS; then
  OBJ="$MAIN"
elif [ -n "$OTRO" ]; then
  OBJ="$OTRO"
else
  echo "vigente: el sistema de main difiere del comprobado; no se mueve (sigue en ${REF:0:7})"
  exit 0
fi
git tag -f vigente "$OBJ" >/dev/null && git push -q -f origin refs/tags/vigente \
  && echo "vigente -> ${OBJ:0:7}" || echo "vigente: no se pudo empujar la marca"
exit 0
