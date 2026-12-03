from tutormfe.hooks import MFE_APPS

@MFE_APPS.add()
def override_all_mfes(mfes):

    # 1) Define aquí todos tus repositorios y ramas
    custom_repos = {
        "learning": {
            "repository": "https://github.com/aprendemx/emi-frontend-app-learning.git",
            "port": 1997,
            "version": "eef0a993d88124d61eed78ad3ef00b85449cbc9e",
        },
        "learner-dashboard": {
            "repository": "https://github.com/aprendemx/emi-frontend-app-learner-dashboard.git",
            "port": 1996,
            "version": "99c25e46791ae956ccee8390b81cd31f0ea2e370",
        },
        "profile": {
            "repository": "https://github.com/aprendemx/emi-frontend-app-profile.git",
            "port": 1995,
            "version": "9e59006d2547b6b1937f96ebcf96bb6100dfa19b",
        },
        "authn":{
            "repository": "https://github.com/aprendemx/emi-frontend-app-authn.git",
            "port": 2000,
            "version": "2e806794893b0da8bb99973d0a0c2581f23d642e",
        },
    }


    # 2) Recorre y reemplaza cada entrada en mfes
    for name, cfg in custom_repos.items():
        # Elimina la definición original (si existiera)
        mfes.pop(name, None)
        # Añade tu fork bajo la misma clave
        mfes[name] = {
            "repository": cfg["repository"],
            "port": cfg["port"],
            "version": cfg["version"],
        }

    # tutor-mfe 22 trae el MFE de catálogo y, si está activo, fija
    # ENABLE_CATALOG_MICROFRONTEND = True: la portada y /courses del LMS
    # redirigen a él y dejan de usar el index.html del tema. EMI conserva la
    # portada del tema; adoptar el catálogo es una decisión de producto aparte.
    mfes.pop("catalog", None)

    return mfes
