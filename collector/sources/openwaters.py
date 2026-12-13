# -*- coding: utf-8 -*-
"""
Open Waters AIS (https://openwaters.io/ais/) - red AIS abierta (D-24, 13/12/2026).

Sustituye a OpenSeaFeed (caído desde el 03/12/2026) y cubrirá València cuando aisstream.io
cierre (31/12/2026). Junta antenas de voluntarios (licencia CC0, conjunto ODbL 1.0), AISHub
(posiciones con ≈ 1 min de retraso; «Data: AISHub contributors») y aisstream.io.

Se usa el WebSocket nativo /v1, que no pide clave (nivel anónimo, gratis para uso no comercial:
2 conexiones, 20 mensajes/s y 100 grados² por conexión; las dos zonas ocupan ≈ 32 grados²).
Si en el .env hay OPENWATERS_API_KEY (ficha personal gratuita), se usa y los límites suben.

Cada evento trae el mensaje AIS ya decodificado con los mismos campos que aisstream.io; aquí solo
se le pone el envoltorio de aisstream para reutilizar parse_frame. Los eventos que Open Waters
reenvía de aisstream.io se descartan: esa fuente ya se recibe directamente y así las dos fuentes
del Collector son independientes (sirve para compararlas y para medir lo que quedará tras el cierre).
"""
import logging
from urllib.parse import quote

from .base import WsSource

log = logging.getLogger("collector.sources")

EXCLUDED_UPSTREAMS = ("aisstream",)


class OpenWatersSource(WsSource):
    name = "openwaters"
    requires_key = False
    base_url = "wss://ais.openwaters.io/v1/stream"

    def __init__(self, api_key, boxes):
        super().__init__(api_key, boxes)
        self.url = self.base_url + (f"?key={quote(api_key, safe='')}" if api_key else "")
        self.status["excluded_upstream"] = 0

    def subscription(self):
        # /v1 usa [lat_min, lon_min, lat_max, lon_max]; el Collector guarda [[sur, oeste], [norte, este]]
        return {"type": "subscribe",
                "bbox": [[s, w, n, e] for (s, w), (n, e) in self.boxes]}

    def adapt(self, obj):
        if not isinstance(obj, dict):
            return None
        kind = obj.get("type")
        if kind == "welcome":
            log.info("[%s] conectado como %s; límites %s", self.name, obj.get("role"), obj.get("limits"))
            return None
        if kind != "event":
            return None
        upstream = str(obj.get("source") or "").split(":")[0]
        if upstream in EXCLUDED_UPSTREAMS:
            self.status["excluded_upstream"] += 1
            return None
        mtype, body = obj.get("msg_type"), obj.get("message")
        if not mtype or not isinstance(body, dict):
            return None
        return {"MessageType": mtype,
                "MetaData": {"MMSI": obj.get("mmsi"), "latitude": obj.get("lat"),
                             "longitude": obj.get("lon"), "time_utc": obj.get("time")},
                "Message": {mtype: body}}
