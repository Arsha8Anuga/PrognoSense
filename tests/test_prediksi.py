import io
import json
import unittest
from unittest.mock import patch

from fastapi import UploadFile

from backend.app.routers.prediksi import BUNDLE, baca_file, prediksi
from engine.validate import KOLOM, validate


def baris_sensor():
    return [['1', str(siklus), *(['0'] * (len(KOLOM) - 2))] for siklus in range(1, 11)]


class TestPrediksi(unittest.TestCase):
    def test_csv_header_dengan_spasi_dan_bom(self):
        rows = [', '.join(KOLOM), *[', '.join(row) for row in baris_sensor()]]
        df = baca_file('\n'.join(rows).encode('utf-8-sig'))
        self.assertEqual(list(df.columns), KOLOM)
        self.assertEqual(validate(df)['mesin_lolos'], ['1'])

    def test_file_nasa_tanpa_header(self):
        data = '\n'.join('  '.join(row) for row in baris_sensor())
        self.assertEqual(validate(baca_file(data.encode()))['mesin_lolos'], ['1'])

    def test_nilai_tak_terbatas_ditolak_dengan_lokasi(self):
        for kolom, nilai in [('set1', 'inf'), ('s2', '-Infinity')]:
            with self.subTest(kolom=kolom, nilai=nilai):
                rows = baris_sensor()
                rows[1][KOLOM.index(kolom)] = nilai
                data = '\n'.join(','.join(row) for row in [KOLOM, *rows]).encode()
                with io.BytesIO(data) as stream, patch.dict(BUNDLE, model=None):
                    response = prediksi(UploadFile(file=stream), rasio=100, sampai_rusak=False)

                self.assertEqual(response.status_code, 422)
                detail = json.loads(response.body)['error']['detail'][0]
                self.assertEqual(detail['kode'], 'angka_tidak_finit')
                self.assertEqual(detail['kolom'], kolom)
                self.assertEqual(detail['baris'], 2)


if __name__ == '__main__':
    unittest.main()
