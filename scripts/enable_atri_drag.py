#!/usr/bin/env python3
"""Enable ATRI's held-drag, immediate still-struggle, 2s break-free, and release-fall animations."""

from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys

PET_ID = "atri"
DEFAULT_WIDGETS_ROOT = Path.home() / (
    "Library/Application Support/kimi-desktop/daimon-share/daimon/"
    "agents/main/blueprint/widgets"
)
PATCH_MARKER = "/* ATRI_DRAG_PATCH_V3_2S */"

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

NEW_HOST = '''    /* ATRI_DRAG_PATCH_V3_2S */
    const STILL_TO_RESIST_DELAY_MS = 220;
    const RESIST_DURATION_MS = 2000;
    let dragStillTimer = 0;
    let resistUntil = 0;
    let seenPetPointer = false;
    let petPointerHeld = false;
    let petDragStart = null;
    let petLastMovePos = null;
    let petDragMoved = false;
    let petEscapedWhileHeld = false;
    let petLastDragDir = 'running_right';

    function isDragState(name) {
      return name === 'running_left' || name === 'running_right';
    }

    function clearDragStillTimer() {
      if (!dragStillTimer) return;
      clearTimeout(dragStillTimer);
      dragStillTimer = 0;
    }

    function beginResist() {
      if (reducedMotion.matches || !manifest?.states.resisting) return;
      clearDragStillTimer();
      interactionStateActive = true;
      if (stateName !== 'resisting') {
        resistUntil = performance.now() + RESIST_DURATION_MS;
        setState('resisting');
        restartAnimationSchedule();
      } else if (!resistUntil) {
        resistUntil = performance.now() + RESIST_DURATION_MS;
      }
    }

    function beginFall(fromBreakFree = false) {
      clearDragStillTimer();
      resistUntil = 0;
      petDragMoved = false;
      if (fromBreakFree && petPointerHeld) {
        petEscapedWhileHeld = true;
      }
      if (reducedMotion.matches || !manifest?.states.failed) {
        interactionStateActive = false;
        setState(preferredStateName);
        scheduleIdleVariant();
        return;
      }
      interactionStateActive = true;
      setState('failed');
      restartAnimationSchedule();
    }

    function scheduleStillToResist() {
      clearDragStillTimer();
      if (reducedMotion.matches || !manifest?.states.resisting) return;
      dragStillTimer = setTimeout(() => {
        dragStillTimer = 0;
        if (petEscapedWhileHeld) return;
        if (petPointerHeld && (petDragMoved || isDragState(stateName))) {
          beginResist();
        } else if (!seenPetPointer && isDragState(stateName)) {
          beginResist();
        }
      }, STILL_TO_RESIST_DELAY_MS);
    }

    function handlePet2DPointer(data) {
      if (!manifest || isThreeManifest(manifest) || !data) return;
      seenPetPointer = true;
      const phase = data.phase;
      const sx = Number.isFinite(data.screenX) ? data.screenX : data.clientX;
      const sy = Number.isFinite(data.screenY) ? data.screenY : data.clientY;
      if (phase === 'down') {
        petPointerHeld = true;
        petEscapedWhileHeld = false;
        petDragStart = Number.isFinite(sx) && Number.isFinite(sy) ? { x: sx, y: sy } : null;
        petLastMovePos = petDragStart ? { x: petDragStart.x, y: petDragStart.y } : null;
        petDragMoved = false;
        return;
      }
      if (phase === 'move') {
        if (!petPointerHeld) return;
        if (typeof data.buttons === 'number' && (data.buttons & 1) === 0) {
          handlePet2DPointer({ phase: 'up', screenX: sx, screenY: sy });
          return;
        }
        if (petEscapedWhileHeld) return;
        if (petDragStart && Number.isFinite(sx) && Number.isFinite(sy)) {
          if (!petDragMoved && Math.hypot(sx - petDragStart.x, sy - petDragStart.y) >= 6) {
            petDragMoved = true;
            clearIdleVariantTimer();
            interactionStateActive = true;
            resistUntil = 0;
            const dx0 = sx - petDragStart.x;
            if (Math.abs(dx0) >= 2) {
              petLastDragDir = dx0 < 0 ? 'running_left' : 'running_right';
            }
            if (!isDragState(stateName) && stateName !== 'resisting') {
              setState(petLastDragDir);
            }
            petLastMovePos = { x: sx, y: sy };
            scheduleStillToResist();
            return;
          }
          if (petDragMoved && petLastMovePos) {
            const dx = sx - petLastMovePos.x;
            const dy = sy - petLastMovePos.y;
            const dist = Math.hypot(dx, dy);
            if (stateName === 'resisting') {
              // Ignore tiny hand jitter while struggling; only resume swing if actively dragged again.
              if (Math.abs(dx) >= 12 || dist >= 16) {
                petLastMovePos = { x: sx, y: sy };
                if (Math.abs(dx) >= 2) {
                  petLastDragDir = dx < 0 ? 'running_left' : 'running_right';
                }
                resistUntil = 0;
                setState(petLastDragDir);
                scheduleStillToResist();
              }
            } else if (Math.abs(dx) >= 4 || dist >= 6) {
              petLastMovePos = { x: sx, y: sy };
              if (Math.abs(dx) >= 2) {
                petLastDragDir = dx < 0 ? 'running_left' : 'running_right';
              }
              if (stateName !== petLastDragDir) {
                setState(petLastDragDir);
              }
              scheduleStillToResist();
            }
          }
        }
        return;
      }
      if (phase === 'up' || phase === 'cancel') {
        const shouldFall = !petEscapedWhileHeld && (petDragMoved || isDragState(stateName) || stateName === 'resisting');
        petPointerHeld = false;
        petEscapedWhileHeld = false;
        petDragStart = null;
        petLastMovePos = null;
        petDragMoved = false;
        clearDragStillTimer();
        if (shouldFall) {
          beginFall(false);
        }
      }
    }

    function handleHostState(nextState) {
      if (!manifest || typeof nextState !== 'string') return;
      if (isDragState(nextState)) {
        if (petEscapedWhileHeld) return;
        petLastDragDir = nextState;
        if (seenPetPointer && petPointerHeld) {
          petDragMoved = true;
          if (stateName === 'resisting') return;
          resistUntil = 0;
          clearIdleVariantTimer();
          interactionStateActive = true;
          if (stateName !== nextState) {
            setState(nextState);
          }
          scheduleStillToResist();
          return;
        }
        if (stateName === 'resisting' || stateName === 'failed') return;
        resistUntil = 0;
        clearIdleVariantTimer();
        interactionStateActive = true;
        if (stateName !== nextState) {
          setState(nextState);
        }
        scheduleStillToResist();
        return;
      }
      if (petEscapedWhileHeld) {
        if (stateName === 'failed') return;
        interactionStateActive = false;
        setState(preferredStateName);
        scheduleIdleVariant();
        return;
      }
      // Host sends 'idle' ~150ms after horizontal movement stops.
      // If the user is still holding ATRI in mid-air (no horizontal movement), immediately struggle!
      if (seenPetPointer && petPointerHeld && (petDragMoved || isDragState(stateName) || stateName === 'resisting')) {
        if (stateName !== 'resisting') {
          beginResist();
        }
        return;
      }
      clearDragStillTimer();
      if (!seenPetPointer && (isDragState(stateName) || stateName === 'resisting') && !reducedMotion.matches) {
        beginResist();
        return;
      }
      if (stateName === 'failed') return;
      resistUntil = 0;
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

OLD_TICK = '''        if (!reducedMotion.matches && now - lastFrameAt >= interval) {
          if (!state.loop && frame >= state.frames - 1) {'''
NEW_TICK = '''        if (!reducedMotion.matches && now - lastFrameAt >= interval) {
          if (stateName === 'resisting' && resistUntil && now >= resistUntil) {
            beginFall(true);
            scheduleAnimationTick();
            return;
          }
          if (!state.loop && frame >= state.frames - 1) {'''

OLD_POINTER_HOOK = "} else if (data.type === 'daimon-pet:pointer') {\n        if (isThreeManifest(manifest) && threePetHandle) {"
NEW_POINTER_HOOK = "} else if (data.type === 'daimon-pet:pointer') {\n        handlePet2DPointer(data);\n        if (isThreeManifest(manifest) && threePetHandle) {"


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


def patch_source(source: str) -> str:
    if PATCH_MARKER in source:
        return source
    updated = source

    # 1. Host block: handle stock, v1, or v2 patched runtime
    if updated.count(OLD_HOST) == 1:
        updated = updated.replace(OLD_HOST, NEW_HOST)
    else:
        prior_host_re = re.compile(
            r"    (?:/\* ATRI_DRAG_PATCH_V\w+ \*/\n    )?const (?:DRAG_RESIST_DELAY_MS|STILL_TO_RESIST_DELAY_MS) = \d+;\n.*?    function handleHostState\(nextState\) \{.*?\n      scheduleIdleVariant\(\);\n    \}",
            re.S,
        )
        matches = list(prior_host_re.finditer(updated))
        if len(matches) != 1:
            raise RuntimeError(f"Unsupported Pet runtime host block (matches={len(matches)}). No changes were made.")
        updated = updated[:matches[0].start()] + NEW_HOST + updated[matches[0].end():]

    # 2. Interval check
    if "stateName !== 'resisting' &&" not in updated:
        if updated.count(OLD_INTERVAL) != 1:
            raise RuntimeError("Unsupported Pet runtime interval block. No changes were made.")
        updated = updated.replace(OLD_INTERVAL, NEW_INTERVAL)

    # 3. Tick block: handle stock, v1, or v2 patched runtime
    if updated.count(OLD_TICK) == 1:
        updated = updated.replace(OLD_TICK, NEW_TICK)
    else:
        prior_tick_re = re.compile(
            r"        if \(!reducedMotion\.matches && now - lastFrameAt >= interval\) \{\n          if \(stateName === 'resisting' && resistUntil && now >= resistUntil\) \{.*?\n            return;\n          \}\n          if \(!state\.loop && frame >= state\.frames - 1\) \{",
            re.S,
        )
        matches = list(prior_tick_re.finditer(updated))
        if len(matches) != 1:
            raise RuntimeError(f"Unsupported Pet runtime tick block (matches={len(matches)}). No changes were made.")
        updated = updated[:matches[0].start()] + NEW_TICK + updated[matches[0].end():]

    # 4. Pointer hook for 2D spritesheet
    if "handlePet2DPointer(data);" not in updated:
        if updated.count(OLD_POINTER_HOOK) != 1:
            raise RuntimeError("Unsupported Pet runtime pointer listener block. No changes were made.")
        updated = updated.replace(OLD_POINTER_HOOK, NEW_POINTER_HOOK)

    return updated


def enable_drag(widgets_root: Path) -> str:
    runtime = find_installed_runtime(widgets_root)
    source = runtime.read_text(encoding="utf-8")
    if PATCH_MARKER in source:
        return f"Already enabled (v3); no changes made: {runtime}"
    updated = patch_source(source)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = runtime.with_name(f"index.html.backup-{timestamp}")
    backup.write_text(source, encoding="utf-8")
    runtime.write_text(updated, encoding="utf-8")
    return (
        f"Enabled ATRI drag interactions (v3, 2s break-free): {runtime}\n"
        f"Backup saved: {backup}\n"
        "Hide and show the pet again. Drag horizontally to swing, hold still to struggle immediately, break free after 2s (or fall on release)."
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
