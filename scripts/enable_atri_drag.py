#!/usr/bin/env python3
"""Enable ATRI's held-drag, still-struggle and release-fall animations."""

from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import sys

PET_ID = "atri"
DEFAULT_WIDGETS_ROOT = Path.home() / (
    "Library/Application Support/kimi-desktop/daimon-share/daimon/"
    "agents/main/blueprint/widgets"
)
OLD_HOST = '''    function handleHostState(nextState) {
      if (!manifest || typeof nextState !== 'string') return;
      if (nextState === 'running_left' || nextState === 'running_right') {
        clearIdleVariantTimer();
        // 只在拖动方向变化时传递一次,100ms 重复 host 消息不再触发重复弹跳
        if (stateName !== nextState) {
          interactionStateActive = true;
          setState(nextState);
        }
        return;
      }
      interactionStateActive = false;
      setState(preferredStateName);
      scheduleIdleVariant();
    }'''
NEW_HOST = '''    const DRAG_RESIST_DELAY_MS = 10000;
    let dragResistTimer = 0;

    function isDragState(name) {
      return name === 'running_left' || name === 'running_right';
    }

    function clearDragResistTimer() {
      if (!dragResistTimer) return;
      clearTimeout(dragResistTimer);
      dragResistTimer = 0;
    }

    function scheduleDragResist() {
      if (dragResistTimer || reducedMotion.matches || !manifest?.states.resisting) return;
      dragResistTimer = setTimeout(() => {
        dragResistTimer = 0;
        if (!isDragState(stateName)) return;
        interactionStateActive = true;
        setState('resisting');
        restartAnimationSchedule();
      }, DRAG_RESIST_DELAY_MS);
    }

    function handleHostState(nextState) {
      if (!manifest || typeof nextState !== 'string') return;
      if (isDragState(nextState)) {
        if (stateName === 'resisting' || stateName === 'failed') return;
        clearIdleVariantTimer();
        interactionStateActive = true;
        if (stateName !== nextState) {
          clearDragResistTimer();
          setState(nextState);
        }
        scheduleDragResist();
        return;
      }
      clearDragResistTimer();
      if (stateName === 'resisting') {
        if (!reducedMotion.matches) {
          interactionStateActive = true;
          setState('failed');
          restartAnimationSchedule();
          return;
        }
      }
      if (stateName === 'failed') return;
      if (isDragState(stateName)) {
        if (!reducedMotion.matches) {
          interactionStateActive = true;
          setState('failed');
          restartAnimationSchedule();
          return;
        }
      }
      interactionStateActive = false;
      setState(preferredStateName);
      scheduleIdleVariant();
    }'''
OLD_INTERVAL = '''        idleFrameRate &&
        stateName !== 'idle_random_1' &&
        stateName !== 'idle_random_2'''
NEW_INTERVAL = '''        idleFrameRate &&
        stateName !== 'idle_random_1' &&
        stateName !== 'idle_random_2' &&
        stateName !== 'resisting' &&
        stateName !== 'failed' '''


def find_installed_runtime(widgets_root: Path) -> Path:
    if not widgets_root.is_dir():
        raise RuntimeError(f"Widget directory does not exist: {widgets_root}")
    for manifest_path in sorted(widgets_root.glob("*/workspace/pet.json")):
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if manifest.get("id") != PET_ID:
            continue
        if "resisting" not in manifest.get("states", {}):
            raise RuntimeError("The installed ATRI pet has no resisting state. Install the full package first.")
        runtime = manifest_path.with_name("index.html")
        if not runtime.is_file():
            raise RuntimeError(f"Installed runtime is missing: {runtime}")
        return runtime
    raise RuntimeError("No installed ATRI pet was found. Install the package first or pass --widgets-root.")


def enable_drag(widgets_root: Path) -> str:
    runtime = find_installed_runtime(widgets_root)
    source = runtime.read_text(encoding="utf-8")
    if "const DRAG_RESIST_DELAY_MS" in source:
        return f"Already enabled; no changes made: {runtime}"
    if source.count(OLD_HOST) != 1 or source.count(OLD_INTERVAL) != 1:
        raise RuntimeError("Unsupported Pet runtime layout. No changes were made.")
    updated = source.replace(OLD_HOST, NEW_HOST).replace(OLD_INTERVAL, NEW_INTERVAL)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = runtime.with_name(f"index.html.backup-{timestamp}")
    backup.write_text(source, encoding="utf-8")
    runtime.write_text(updated, encoding="utf-8")
    return (
        f"Enabled ATRI drag interactions: {runtime}\n"
        f"Backup saved: {backup}\n"
        "Hide and show the pet again. Drag to hold, wait 10 seconds to struggle, release to fall."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--widgets-root",
        type=Path,
        default=DEFAULT_WIDGETS_ROOT,
        help="Blueprint widgets directory (defaults to the macOS Kimi Work location)",
    )
    args = parser.parse_args()
    try:
        print(enable_drag(args.widgets_root.expanduser()))
        return 0
    except RuntimeError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
