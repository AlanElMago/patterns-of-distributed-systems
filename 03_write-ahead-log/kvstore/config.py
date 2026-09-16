logconfig_dict = {  # pyright: ignore[reportUnknownVariableType]
    'version': 1,
    'disable_existing_loggers': False,
    'root': {'level': 'INFO', 'handlers': []},
    'formatters': {
        'access': {
            'format': '%(message)s',
            'class': 'logging.Formatter',
        },
        'default': {
            'format': '%(asctime)s %(levelname)-8s %(name)s.%(funcName)s %(message)s',
            'datefmt': '%Y-%m-%d %H:%M:%S',
            'class': 'logging.Formatter',
        },
    },
    'handlers': {
        'access': {
            'class': 'logging.FileHandler',
            'formatter': 'access',
            'filename': 'logs/access.log',
            'mode': 'a',
        },
        'app': {
            'class': 'logging.FileHandler',
            'formatter': 'default',
            'filename': 'logs/app.log',
            'mode': 'a',
        },
    },
    'loggers': {
        'gunicorn.access': {
            'level': 'INFO',
            'handlers': ['access'],
            'propagate': True,
            'qualname': 'gunicorn.access',
        },
        'gunicorn.error': {
            'level': 'INFO',
            'handlers': ['app'],
            'propagate': True,
            'qualname': 'gunicorn.error',
        },
        'gunicorn.app': {
            'level': 'DEBUG',
            'handlers': ['app'],
            'propagate': True,
            'qualname': 'gunicorn.app',
        },
    },
}
