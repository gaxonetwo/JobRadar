"""Preview the Radar page with an empty temporary database, never personal data."""

from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn

from jobradar.config import AppConfig, Secrets, Settings
from jobradar.db.repo import Repo, init_db, make_engine
from jobradar.web.app import create_app


def main() -> None:
    with TemporaryDirectory(prefix="jobradar-preview-") as directory:
        engine = make_engine(Path(directory) / "preview.db")
        init_db(engine)
        settings = Settings(config=AppConfig(), secrets=Secrets())
        app = create_app(settings, Repo(engine))
        uvicorn.run(app, host="127.0.0.1", port=8899, log_level="warning")


if __name__ == "__main__":
    main()
