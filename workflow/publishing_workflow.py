"""Publishing preparation. Uploading is DISABLED.

``prepare_package`` collects everything a human needs to upload manually (or a future
YouTube API integration would use) into exports/upload_package/, and refuses unless:
  * the FINAL gate is approved by a person and the approved video file is unchanged, and
  * the final QC report says PASS.

There is no upload code in this project. If YouTube API publishing is added later it must
use OAuth with the minimal ``youtube.upload`` scope, store tokens outside the repository,
upload as *private* first, and still require ``publishing.enabled: true`` plus FINAL approval.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from modules.common import read_json, settings, write_json
from workflow.approval_manager import ApprovalManager


class PublishingDisabled(RuntimeError):
    pass


def prepare_package(project_dir: Path) -> Path:
    project_dir = Path(project_dir)
    am = ApprovalManager(project_dir)
    if not am.is_approved("FINAL"):
        raise PublishingDisabled("FINAL approval missing (or the video changed after approval).")
    qc = read_json(project_dir / "reports" / "final_qc.json")
    if not qc or qc.get("result") != "PASS":
        raise PublishingDisabled("Final QC has not passed.")
    pkg = project_dir / "exports" / "upload_package"
    pkg.mkdir(parents=True, exist_ok=True)
    video = Path(am.data["approvals"]["FINAL"]["artifact"])
    for src in [video, project_dir / "subtitles" / "subtitles.en.srt", project_dir / "thumbnails" / "thumbnail.jpg",
                project_dir / "metadata" / "metadata.md"]:
        if src.exists():
            shutil.copy2(src, pkg / src.name)
    write_json(pkg / "README.json", {"upload": "manual", "visibility": "private first, then public after review",
                                     "publishing_enabled": settings()["publishing"]["enabled"]})
    return pkg


def publish(*_, **__) -> None:
    raise PublishingDisabled("Automatic publishing is not implemented and is disabled by design.")
