from typing import Final

LOGGING: Final[dict] = {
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
        'uvicorn.access': {
            'level': 'INFO',
            'handlers': ['access'],
            'propagate': True,
            'qualname': 'uvicorn.access',
        },
        'uvicorn.error': {
            'level': 'INFO',
            'handlers': ['app'],
            'propagate': True,
            'qualname': 'uvicorn.error',
        },
        'uvicorn.app': {
            'level': 'INFO',
            'handlers': ['app'],
            'propagate': True,
            'qualname': 'uvicorn.app',
        },
    },
}
