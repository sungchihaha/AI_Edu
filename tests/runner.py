"""원본 DB 스냅샷으로 테스트 DB를 만드는 러너.

1. tests/data/baseline.sqlite3(2022 원본 DB를 기준점 때 복사)를 임시 폴더에 복사한다.
2. 그 복사본을 테스트 DB로 삼아, 지금 가상환경의 판으로 migrate 한다(keepdb — 데이터를 지우지 않는다).
3. 검색 색인을 다시 만든다(update_index) — 실제 DB를 올릴 때와 같은 순서다.
4. 끝나면 임시 폴더를 지운다. 스냅샷 파일 자체는 바뀌지 않는다.

명령: manage.py test tests --testrunner tests.runner.SnapshotRunner
"""

import os
import shutil
import tempfile
from pathlib import Path

from django.core.management import call_command
from django.db import connections
from django.test.runner import DiscoverRunner

SNAPSHOT = Path(__file__).resolve().parent / "data" / "baseline.sqlite3"


class SnapshotRunner(DiscoverRunner):
    def setup_databases(self, **kwargs):
        self._snapshot_dir = tempfile.mkdtemp(prefix="bakerydemo-test-")
        path = os.path.join(self._snapshot_dir, "test.sqlite3")
        shutil.copyfile(SNAPSHOT, path)
        connections["default"].settings_dict["TEST"].update(NAME=path, SERIALIZE=False)
        self.keepdb = True  # 복사한 데이터를 지우지 않고 migrate만 한다
        old_config = super().setup_databases(**kwargs)
        call_command("update_index", verbosity=0)
        return old_config

    def teardown_databases(self, old_config, **kwargs):
        super().teardown_databases(old_config, **kwargs)
        connections.close_all()
        shutil.rmtree(self._snapshot_dir, ignore_errors=True)
