import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import config
from .deps import BUNDLE, muat_model
from .logging_mw import RequestLoggingMiddleware, request_logger
from .routers import analisis, armada, prediksi


@asynccontextmanager
async def lifespan(app):
    with request_logger(config.LOG_DIR) as logger:
        app.state.request_logger = logger
        muat_model()          # sekali saat startup (Kontrak 5)
        yield


app = FastAPI(title='PrognoSense API', version='1.0.0', lifespan=lifespan)
cors_origin = os.getenv('CORS_ORIGIN', '')
app.add_middleware(CORSMiddleware, allow_origins=[cors_origin] if cors_origin else [],
                   allow_methods=['*'], allow_headers=['*'])
app.add_middleware(RequestLoggingMiddleware)


@app.get('/health', tags=['Health'])
def health():
    return {'status': 'ok', 'model_version': BUNDLE.get('versi'), 'dimuat': BUNDLE.get('dimuat')}


app.include_router(armada.router, prefix='/api', tags=['Armada'])
app.include_router(analisis.router, prefix='/api', tags=['Analisis'])
app.include_router(prediksi.router, prefix='/api', tags=['Prediksi'])
