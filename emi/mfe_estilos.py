import os
from tutor import hooks
from tutormfe.hooks import PLUGIN_SLOTS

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


# learning: lo que el fork quitaba del JSX, ahora por configuración.
# Panel lateral de Progreso (estado de la constancia y enlaces relacionados).
PLUGIN_SLOTS.add_items([
    (
        "learning",
        "org.openedx.frontend.learning.progress_tab_certificate_status_side_panel.v1",
        "{ op: PLUGIN_OPERATIONS.Hide, widgetId: 'default_contents' }",
    ),
    (
        "learning",
        "org.openedx.frontend.learning.progress_tab_related_links.v1",
        "{ op: PLUGIN_OPERATIONS.Hide, widgetId: 'default_contents' }",
    ),
])

# Sin pie de página en learning. Indigo inserta su pie en este slot; se vacía en
# runtime-final, que corre al último, para no depender del orden de los plugins.
hooks.Filters.ENV_PATCHES.add_item((
    "mfe-env-config-runtime-final",
    """
    if (process.env.APP_ID == 'learning') {
      config.pluginSlots['org.openedx.frontend.layout.footer.v1'] = { keepDefault: false, plugins: [] };
    }""",
))
