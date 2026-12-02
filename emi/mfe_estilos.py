import os
from tutor import hooks

# EMI: estilos para MFEs sin fork (account y discussions) y para los estilos
# de authn y learning, que salieron de sus forks.
# Antes de compilar, el patch escribe src/_emi.scss y lo importa al final de
# src/index.scss, para que sus reglas ganen a las de upstream. Los estilos
# viven como .scss en mfe-estilos/.
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mfe-estilos")

def leer(nombre):
    with open(os.path.join(DIR, nombre), encoding="utf-8") as f:
        return f.read()

# authn no lleva encabezado.scss: el MFE de authn no dibuja el encabezado del sitio.
HOJAS = {
    "account": ["encabezado.scss", "account.scss"],
    "discussions": ["encabezado.scss", "discussions.scss"],
    "authn": ["authn.scss"],
    # learning tampoco lleva encabezado.scss: learning.scss trae su propio estilo del encabezado.
    "learning": ["learning.scss"],
}

for app, hojas in HOJAS.items():
    css = "\n".join(leer(h) for h in hojas)
    patch = (
        'COPY <<"EMI_EOF" /openedx/app/src/_emi.scss\n' + css + "\nEMI_EOF\n"
        + "RUN printf '\\n@import \"./emi\";\\n' >> /openedx/app/src/index.scss\n"
    )
    hooks.Filters.ENV_PATCHES.add_item(("mfe-dockerfile-pre-npm-build-" + app, patch))
