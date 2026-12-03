import os
from tutor import hooks
from tutormfe.hooks import PLUGIN_SLOTS

# EMI: estilos para MFEs sin fork (account y discussions) y para los estilos
# de authn, learning y learner-dashboard, que salieron de sus forks.
# Antes de compilar, el patch escribe src/_emi.scss y lo importa al final de la
# hoja raíz del MFE (src/index.scss, salvo lo que diga ENTRADA), para que sus
# reglas ganen a las de upstream. Si la hoja raíz no existe, el build falla en
# lugar de dejar los estilos fuera sin avisar. Los estilos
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
    "learner-dashboard": ["learner-dashboard.scss"],
}

# Hoja raíz donde se importa _emi.scss. learner-dashboard no tiene src/index.scss:
# su hoja principal es src/App.scss (la importa App.jsx).
ENTRADA = {"learner-dashboard": "App.scss"}

for app, hojas in HOJAS.items():
    css = "\n".join(leer(h) for h in hojas)
    patch = (
        # Tutor renderiza los patches con Jinja: {% raw %} evita que una secuencia
        # como {{ o {# dentro del SCSS (aunque sea en un comentario) rompa el build.
        'COPY <<"EMI_EOF" /openedx/app/src/_emi.scss\n'
        + "{% raw %}" + css + "{% endraw %}" + "\nEMI_EOF\n"
        + "RUN test -f /openedx/app/src/{0} && printf '\\n@import \"./emi\";\\n' >> /openedx/app/src/{0}\n".format(ENTRADA.get(app, "index.scss"))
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

# Sin pie de página en learning ni en learner-dashboard. Indigo inserta su pie en este slot; se vacía en
# runtime-final, que corre al último, para no depender del orden de los plugins.
hooks.Filters.ENV_PATCHES.add_item((
    "mfe-env-config-runtime-final",
    """
    // process.env.APP_ID lo sustituye webpack en los MFEs legados; en las apps de
    // frontend-base (shim de compatibilidad, sin try) process no existe.
    try {
      // learning y learner-dashboard: sin pie (como sus forks). Los demás MFEs: el
      // pie por defecto con el logo de EMI, sin el IndigoFooter (enlaces genéricos
      // y logos que el tema emi no tiene).
      const sinPie = ['learning', 'learner-dashboard'].includes(process.env.APP_ID);
      config.pluginSlots['org.openedx.frontend.layout.footer.v1'] = { keepDefault: !sinPie, plugins: [] };
    } catch (e) { /* frontend-base: no aplica */ }
    // Slots que configura Indigo en los MFEs legados. En Ulmo nunca se aplicaron
    // (el env.config fallaba antes de llegar a ellos), así que lo que EMI muestra
    // es el contenido por defecto: logo de EMI, sin botón de tema, ayuda y Studio
    // de upstream. Se fija ese resultado; adoptar algo de Indigo es otra decisión.
    for (const slot of [
      'logo_slot',
      'desktop_secondary_menu_slot',
      'learning_help_slot',
      'org.openedx.frontend.layout.studio_header_search_button_slot.v1',
      'org.openedx.frontend.layout.studio_footer.v1',
      'org.openedx.frontend.account.additional_profile_fields.v1',
    ]) {
      config.pluginSlots[slot] = { keepDefault: true, plugins: [] };
    }
    try {
    } catch (e) { /* frontend-base: no aplica */ }""",
))
