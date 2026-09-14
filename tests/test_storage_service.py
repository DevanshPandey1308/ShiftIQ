import io
import unittest

from botocore.exceptions import ClientError

from app.services.storage_service import (
    ObjectNotFoundError,
    S3ObjectStorage,
    build_baseline_object_key,
    build_batch_object_key,
)


class MemoryS3Client:
    def __init__(self):
        self.objects = {}

    def upload_fileobj(self, fileobj, bucket, key):
        self.objects[(bucket, key)] = fileobj.read()

    def download_fileobj(self, bucket, key, fileobj):
        try:
            fileobj.write(self.objects[(bucket, key)])
        except KeyError as exc:
            raise ClientError({"Error": {"Code": "NoSuchKey"}}, "GetObject") from exc

    def delete_object(self, Bucket, Key):
        self.objects.pop((Bucket, Key), None)

    def head_object(self, Bucket, Key):
        if (Bucket, Key) not in self.objects:
            raise ClientError({"Error": {"Code": "404"}}, "HeadObject")


class StorageServiceTests(unittest.TestCase):
    def setUp(self):
        self.client = MemoryS3Client()
        self.storage = S3ObjectStorage(self.client, "shiftiq")

    def test_object_keys_are_deterministic_and_isolated_by_owner_and_type(self):
        baseline_key = build_baseline_object_key(7, 30, "baseline.csv")
        batch_key = build_batch_object_key(7, 39, "batch.csv")

        self.assertEqual(baseline_key, "baselines/7/30/source.csv")
        self.assertEqual(batch_key, "batches/7/39/source.csv")
        self.assertNotEqual(batch_key, build_batch_object_key(8, 39, "batch.csv"))

    def test_upload_download_delete_and_exists_round_trip(self):
        key = build_batch_object_key(7, 39, "batch.csv")
        self.storage.upload_fileobj(key, io.BytesIO(b"age,city\n20,Delhi\n"))

        self.assertTrue(self.storage.exists(key))
        self.assertEqual(self.storage.download_bytes(key), b"age,city\n20,Delhi\n")
        self.storage.delete_object(key)
        self.assertFalse(self.storage.exists(key))

    def test_upload_rewinds_a_stream_consumed_by_tabular_processing(self):
        key = build_baseline_object_key(7, 30, "baseline.csv")
        contents = b"age,city\n20,Delhi\n"
        stream = io.BytesIO(contents)
        stream.read()

        self.storage.upload_fileobj(key, stream)

        self.assertEqual(self.storage.download_bytes(key), contents)

    def test_missing_object_is_reported_without_substituting_another_key(self):
        missing_key = build_baseline_object_key(7, 30, "baseline.csv")

        self.assertFalse(self.storage.exists(missing_key))
        with self.assertRaises(ObjectNotFoundError):
            self.storage.download_bytes(missing_key)


if __name__ == "__main__":
    unittest.main()
