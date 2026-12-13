# -*- coding: utf-8 -*-
"""Tests de la fuente Open Waters AIS (D-24): adaptación del formato /v1 y filtro de aisstream."""
import asyncio
import json
import unittest
from datetime import datetime, timezone

from collector.config import KNOWN_SOURCES
from collector.sources import SOURCE_CLASSES
from collector.sources.base import SourceError
from collector.sources.openwaters import OpenWatersSource
from collector.storage import FIXED_SOURCES

T = "2026-12-13T14:36:12.188271499Z"
T_EPOCH = int(datetime(2026, 12, 13, 14, 36, 12, tzinfo=timezone.utc).timestamp())
BOXES = [[[39.3, -0.45], [39.6, -0.1]], [[37.0, -3.5], [42.0, 2.9]]]


def event(source="station:ed25519:abc", msg_type="PositionReport", message=None, **kw):
    if message is None:
        message = {"MessageID": 1, "UserID": 255803480, "Valid": True, "NavigationalStatus": 0,
                   "Sog": 10.3, "Longitude": -0.2476, "Latitude": 39.4165, "Cog": 89, "TrueHeading": 92}
    ev = {"type": "event", "id": "x", "time": T, "source": source, "station": source,
          "mmsi": 255803480, "msg_type": msg_type, "lat": 39.4165, "lon": -0.2476,
          "message": message, "synthesized": False}
    ev.update(kw)
    return json.dumps(ev)


class TestOpenWaters(unittest.TestCase):
    def setUp(self):
        self.src = OpenWatersSource("", BOXES)
        self.q = asyncio.Queue()

    def feed(self, payload):
        self.src._handle_payload(payload, self.q)
        out = []
        while not self.q.empty():
            out.append(self.q.get_nowait())
        return out

    def test_registered_everywhere(self):
        self.assertIn("openwaters", KNOWN_SOURCES)
        self.assertIs(SOURCE_CLASSES["openwaters"], OpenWatersSource)
        self.assertEqual(FIXED_SOURCES["openwaters"], 3)
        self.assertEqual(FIXED_SOURCES["openseafeed"], 1)    # los números antiguos no cambian
        self.assertEqual(FIXED_SOURCES["aisstream"], 2)

    def test_subscription_uses_v1_bbox_order(self):
        self.assertEqual(self.src.subscription(),
                         {"type": "subscribe", "bbox": [[39.3, -0.45, 39.6, -0.1], [37.0, -3.5, 42.0, 2.9]]})
        self.assertEqual(self.src.url, "wss://ais.openwaters.io/v1/stream")

    def test_key_goes_in_url_when_present(self):
        self.assertEqual(OpenWatersSource("ak1.a/b", BOXES).url, "wss://ais.openwaters.io/v1/stream?key=ak1.a%2Fb")

    def test_position_event_is_parsed(self):
        [m] = self.feed(event())
        self.assertEqual((m.source, m.mmsi, m.ts, m.lat, m.lon, m.sog, m.cog, m.heading, m.nav_status),
                         ("openwaters", 255803480, T_EPOCH, 39.4165, -0.2476, 10.3, 89, 92, 0))
        self.assertEqual(self.src.status["parsed"], 1)
        self.assertIsNotNone(self.src.status["last_msg_ts"])

    def test_static_event_is_parsed(self):
        body = {"MessageID": 5, "UserID": 255803480, "Valid": True, "ImoNumber": 9462615, "CallSign": "LXAL",
                "Name": "ASTROLABE", "Type": 90, "Dimension": {"A": 85, "B": 15, "C": 10, "D": 10},
                "Eta": {"Month": 12, "Day": 14, "Hour": 8, "Minute": 0}, "MaximumStaticDraught": 3.6,
                "Destination": "ESVLC"}
        [m] = self.feed(event(msg_type="ShipStaticData", message=body))
        self.assertEqual((m.name, m.imo, m.length_m, m.destination, m.draught_m), ("ASTROLABE", 9462615, 100.0, "ESVLC", 3.6))
        self.assertIsNotNone(m.eta_utc)

    def test_aishub_and_volunteers_are_kept(self):
        for s in ("aishub", "udp:abc", "station:ed25519:x", "peer:y"):
            self.assertEqual(len(self.feed(event(source=s))), 1, s)

    def test_aisstream_relay_is_dropped(self):
        self.assertEqual(self.feed(event(source="aisstream")), [])
        self.assertEqual(self.src.status["excluded_upstream"], 1)
        self.assertIsNone(self.src.status["last_msg_ts"])    # no cuenta como dato propio

    def test_welcome_and_unknown_types_are_ignored(self):
        welcome = json.dumps({"type": "welcome", "role": "anonymous", "limits": {"rate": 20}})
        self.assertEqual(self.feed(welcome), [])
        self.assertEqual(self.feed(event(msg_type="CoordinatedUTCInquiry", message={"MessageID": 10})), [])
        self.assertEqual(self.feed("no es json"), [])

    def test_error_frame_raises(self):
        with self.assertRaises(SourceError):
            self.feed(json.dumps({"type": "error", "error": "area too large"}))

    def test_invalid_message_is_dropped(self):
        bad = {"MessageID": 1, "UserID": 255803480, "Valid": False, "Longitude": 181, "Latitude": 91}
        self.assertEqual(self.feed(event(message=bad)), [])


class TestZoneGapsWithLateSource(unittest.TestCase):
    """Huecos de zona cuando se añade una fuente nueva a mitad de la captura (queries.gaps)."""

    def build(self, ow_first):
        import shutil
        from collector import queries
        from collector.messages import parse_frame
        from collector.storage import ZoneStore
        from collector.zone_worker import ZoneWorker
        from tests.helpers import make_data_dir, pos_frame, valencia

        d = make_data_dir()
        self.addCleanup(shutil.rmtree, d, True)
        zone = valencia(d)
        self.assertIn("openwaters", zone.sources)
        st = ZoneStore(zone, "TEST-01").open()
        t = 1_796_000_000
        st.startup(t)
        w = ZoneWorker(zone, st, t)
        for src in ("aisstream", "openseafeed"):
            w.handle(parse_frame(pos_frame(mmsi=224000001, ts=t + 10), src, t + 11))
        w.gaps.on_source_down("aisstream", t + 1000, "network_failure")
        w.gaps.on_source_down("openseafeed", t + 1200, "network_failure")
        if ow_first is not None:   # openwaters da datos cada minuto desde ow_first (sin silencios)
            for k in range(ow_first, 1601, 60):
                w.handle(parse_frame(pos_frame(mmsi=224000002, ts=t + k), "openwaters", t + k))
        for src in ("aisstream", "openseafeed"):
            w.handle(parse_frame(pos_frame(mmsi=224000003, ts=t + 1500), src, t + 1500))
        w.tick(t + 1600)
        st.shutdown()
        g = queries.gaps(zone, t, t + 3000, now=t + 3000)
        return [(x["start"], x["end"]) for x in g["zone_gaps"]], t

    def test_old_zone_gap_survives_if_new_source_has_no_data(self):
        gaps, t = self.build(ow_first=None)
        self.assertEqual(len(gaps), 1)        # t+1200 .. t+1500, como antes de añadir openwaters

    def test_new_source_covers_only_from_its_first_data(self):
        from collector.storage import iso
        gaps, t = self.build(ow_first=1320)   # openwaters empieza a dar datos a mitad del corte
        first_minute = (t + 1320) // 60 * 60  # la cobertura se cuenta por minutos
        self.assertEqual(gaps, [(iso(t + 1200), iso(first_minute))])

    def test_new_source_with_data_before_the_cut_fills_it(self):
        gaps, _ = self.build(ow_first=100)    # openwaters ya funcionaba: no hay hueco de zona
        self.assertEqual(gaps, [])


if __name__ == "__main__":
    unittest.main()
