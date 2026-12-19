"""Universal read-only sensory probes for 360-degree game auditing.

Gives non-code & code specialists real eyes, ears, 3D X-ray, profiler telemetry,
font/localization glyph checks, and economy/network safety scanners without ever
mutating the target game directory (Gate.RO).

CLI:
  python -m my_agents.sensors vision --project DIR [--mode scan|desktop|video|godot] [--out OUT] [--burst 5] [--interval-ms 120]
  python -m my_agents.sensors audio  --project DIR [--out OUT] [--spectrograms 4]
  python -m my_agents.sensors mesh   --project DIR
  python -m my_agents.sensors perf   --project DIR
  python -m my_agents.sensors l10n   --project DIR
  python -m my_agents.sensors sim    --project DIR
  python -m my_agents.sensors auto   --project DIR --tag ECHO [--out OUT]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import wave
from typing import Any, Dict, List, Optional, Tuple

SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", ".godot", ".import", "Library",
    "Temp", "Logs", "Intermediate", "Saved", "Binaries", "DerivedDataCache",
    "__pycache__", ".venv", "venv", "dist", "build", "target",
}

CODE_EXTS = {".gd", ".cs", ".luau", ".lua", ".ts", ".tsx", ".js", ".jsx", ".cpp", ".h", ".hpp", ".py"}
SCENE_EXTS = {".tscn", ".scn", ".rbxlx", ".unity", ".prefab", ".umap"}
AUDIO_EXTS = {".wav", ".ogg", ".mp3", ".flac", ".m4a"}
IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".tga", ".bmp", ".dds", ".ktx2"}
MESH_EXTS = {".glb", ".gltf", ".obj", ".fbx", ".dae", ".blend"}
SHADER_EXTS = {".gdshader", ".shader", ".hlsl", ".glsl", ".fx", ".usf", ".ush"}
FONT_EXTS = {".ttf", ".otf"}
VIDEO_EXTS = {".mp4", ".mkv", ".webm", ".avi", ".mov"}


def _iter_files(root: pathlib.Path, max_files: int = 25000) -> List[pathlib.Path]:
    out: List[pathlib.Path] = []
    if not root.exists():
        return out
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        base = pathlib.Path(dirpath)
        for fn in filenames:
            out.append(base / fn)
            if len(out) >= max_files:
                return out
    return out


def _rel(p: pathlib.Path, root: pathlib.Path) -> str:
    try:
        return p.relative_to(root).as_posix()
    except ValueError:
        return p.as_posix()


# ---------------------------------------------------------------------------
# 1. VISION SENSOR (Eyes: single screenshot, burst capture, video burst, scan)
# ---------------------------------------------------------------------------

def _analyze_image_file(img_path: pathlib.Path) -> Dict[str, Any]:
    info: Dict[str, Any] = {"file": img_path.as_posix(), "bytes": img_path.stat().st_size}
    try:
        from PIL import Image
        import numpy as np
        with Image.open(img_path) as im:
            info["width"], info["height"] = im.size
            info["mode"] = im.mode
            gray = np.asarray(im.convert("L"), dtype="float32")
            info["mean_luma"] = round(float(gray.mean()), 2)
            info["std_contrast"] = round(float(gray.std()), 2)
            p5, p95 = float(np.percentile(gray, 5)), float(np.percentile(gray, 95))
            info["dynamic_range_p95_p5"] = round(p95 - p5, 2)
            info["mostly_blank_or_black"] = bool(info["std_contrast"] < 4.0)
    except Exception as exc:
        info["note"] = str(exc)
    return info


def probe_vision(
    project: Optional[pathlib.Path],
    mode: str = "scan",
    out_dir: Optional[pathlib.Path] = None,
    burst: int = 4,
    interval_ms: int = 140,
    video_path: Optional[pathlib.Path] = None,
) -> Dict[str, Any]:
    out = out_dir or pathlib.Path(tempfile.mkdtemp(prefix="my_agents_vision_"))
    out.mkdir(parents=True, exist_ok=True)
    res: Dict[str, Any] = {"sensor": "vision", "mode": mode, "out_dir": out.as_posix(), "captured": []}

    if mode == "desktop":
        burst = max(1, min(int(burst), 20))
        try:
            from PIL import ImageGrab
            for idx in range(burst):
                frame = ImageGrab.grab()
                fp = out / f"burst_{idx:02d}_{int(time.time() * 1000)}.png"
                frame.save(fp)
                res["captured"].append(_analyze_image_file(fp))
                if idx + 1 < burst:
                    time.sleep(max(0.03, interval_ms / 1000.0))
            res["status"] = "ok"
        except Exception as exc:
            res["status"] = "blocked_session"
            res["error"] = f"Desktop grab unavailable in isolated/headless session: {exc}"
        return res

    if mode == "video" and video_path and video_path.exists():
        burst = max(2, min(int(burst), 16))
        try:
            import cv2
            cap = cv2.VideoCapture(str(video_path))
            total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
            indices = [int(i * max(total - 1, 1) / max(burst - 1, 1)) for i in range(burst)] if total > 0 else list(range(burst))
            prev_luma = None
            for k, fidx in enumerate(indices):
                cap.set(cv2.CAP_PROP_POS_FRAMES, fidx)
                ok, frame = cap.read()
                if not ok:
                    continue
                fp = out / f"video_burst_{k:02d}_f{fidx}.png"
                cv2.imwrite(str(fp), frame)
                meta = _analyze_image_file(fp)
                if prev_luma is not None and "mean_luma" in meta:
                    meta["luma_flash_delta"] = round(abs(meta["mean_luma"] - prev_luma), 2)
                prev_luma = meta.get("mean_luma", prev_luma)
                res["captured"].append(meta)
            cap.release()
            res["status"] = "ok"
        except Exception as exc:
            res["status"] = "error"
            res["error"] = str(exc)
        return res

    if mode == "godot" and project and project.exists():
        godot_bin = os.environ.get("GODOT_BIN") or shutil.which("godot")
        if not godot_bin:
            cand_dir = pathlib.Path("C:/Godot")
            if cand_dir.exists():
                exes = sorted(cand_dir.glob("Godot*console*.exe")) or sorted(cand_dir.glob("Godot*.exe"))
                if exes:
                    godot_bin = str(exes[-1])
        if not godot_bin:
            res["status"] = "no_godot_binary"
            return res
        # Write temporary movie-maker / screenshot capture Output strictly inside out_dir (never modifies game tree!)
        avi_out = out / "godot_burst.avi"
        png_out = out / "godot_frame.png"
        lock_file = out / ".godot_probe.lock"
        lock_file.write_text(str(os.getpid()), encoding="utf-8")
        try:
            cmd = [
                godot_bin,
                "--path", str(project),
                "--write-movie", str(png_out),
                "--fixed-fps", "12",
                "--quit-after", str(max(4, min(burst * 3, 36))),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
            produced = sorted(out.glob("godot_frame*.png"))
            for fp in produced[:12]:
                res["captured"].append(_analyze_image_file(fp))
            res["status"] = "ok" if produced else "ran_no_frames"
            res["exit_code"] = proc.returncode
            res["log_tail"] = (proc.stderr or proc.stdout or "")[-1200:]
        except Exception as exc:
            res["status"] = "error"
            res["error"] = str(exc)
        finally:
            try:
                lock_file.unlink()
            except OSError:
                pass
            for tmp_avi in out.glob("*.avi"):
                try:
                    tmp_avi.unlink()
                except OSError:
                    pass
        return res

    # Default: 'scan' — inspect project shaders, particles, UI scenes, existing screenshots & playtest videos
    if not project or not project.exists():
        res["status"] = "missing_project"
        return res

    files = _iter_files(project)
    shaders = [_rel(p, project) for p in files if p.suffix.lower() in SHADER_EXTS]
    videos = [p for p in files if p.suffix.lower() in VIDEO_EXTS]
    Existing_shots = [
        p for p in files
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
        and any(k in p.as_posix().lower() for k in ("screen", "shot", "capture", "preview", "ui", "promo", "artifact"))
    ]

    particle_refs: List[str] = []
    ui_scenes: List[str] = []
    for p in files:
        suf = p.suffix.lower()
        if suf in SCENE_EXTS or suf in {".gd", ".luau", ".lua", ".cs"}:
            if p.stat().st_size > 2_500_000:
                continue
            txt = p.read_text(encoding="utf-8", errors="ignore")
            rel = _rel(p, project)
            if any(k in txt for k in ("GPUParticles", "CPUParticles", "ParticleEmitter", "ParticleSystem", "Trail", "Beam", "WorldEnvironment")):
                particle_refs.append(rel)
            if any(k in txt for k in ("CanvasLayer", "Control", "ScreenGui", "Canvas", "Button", "TextureButton", "TextLabel")):
                ui_scenes.append(rel)

    res.update({
        "status": "ok",
        "shader_count": len(shaders),
        "shaders_sample": shaders[:25],
        "vfx_particle_files_count": len(particle_refs),
        "vfx_particle_files_sample": particle_refs[:25],
        "ui_files_count": len(ui_scenes),
        "ui_files_sample": ui_scenes[:25],
        "existing_screenshots_analyzed": [_analyze_image_file(p) for p in Existing_shots[:10]],
        "playtest_videos": [_rel(v, project) for v in videos[:10]],
    })
    if videos and not res["captured"]:
        vid_probe = probe_vision(project, mode="video", out_dir=out, burst=4, video_path=videos[0])
        res["auto_extracted_video_burst"] = vid_probe.get("captured", [])
    return res


# ---------------------------------------------------------------------------
# 2. AUDIO SENSOR (Ears: LUFS/RMS, Peak Clipping, Leading Silence, Loop Seam, Spectrogram, Orphan/Missing SFX)
# ---------------------------------------------------------------------------

def _decode_pcm_mono_f32(audio_path: pathlib.Path, ffmpeg_bin: Optional[str], max_sec: int = 45) -> Tuple[Optional[Any], int]:
    import numpy as np
    if audio_path.suffix.lower() == ".wav":
        try:
            with wave.open(str(audio_path), "rb") as wf:
                sr = wf.getframerate()
                nch = max(1, wf.getnchannels())
                sw = wf.getsampwidth()
                nframes = min(wf.getnframes(), sr * max_sec)
                raw = wf.readframes(nframes)
                if sw == 2:
                    arr = np.frombuffer(raw, dtype="<i2").astype("float32") / 32768.0
                elif sw == 1:
                    arr = (np.frombuffer(raw, dtype="u1").astype("float32") - 128.0) / 128.0
                elif sw == 4:
                    arr = np.frombuffer(raw, dtype="<i4").astype("float32") / 2147483648.0
                else:
                    arr = None
                if arr is not None:
                    if nch > 1:
                        arr = arr.reshape(-1, nch).mean(axis=1)
                    return arr, sr
        except Exception:
            pass

    if not ffmpeg_bin:
        return None, 0
    try:
        cmd = [
            ffmpeg_bin, "-nostdin", "-v", "error",
            "-t", str(max_sec), "-i", str(audio_path),
            "-ac", "1", "-ar", "22050", "-f", "f32le", "pipe:1",
        ]
        proc = subprocess.run(cmd, capture_output=True, timeout=15)
        if proc.returncode == 0 and proc.stdout:
            arr = np.frombuffer(proc.stdout, dtype="<f4")
            return arr, 22050
    except Exception:
        pass
    return None, 0


def _render_spectrogram_png(samples: Any, sr: int, out_png: pathlib.Path) -> Optional[str]:
    try:
        import numpy as np
        from PIL import Image
        if samples is None or len(samples) < 1024:
            return None
        win = 512
        hop = 256
        n_frames = min(640, (len(samples) - win) // hop)
        if n_frames < 8:
            return None
        hann = np.hanning(win).astype("float32")
        cols = []
        for i in range(n_frames):
            seg = samples[i * hop : i * hop + win] * hann
            mag = np.abs(np.fft.rfft(seg))[:256]
            db = 20.0 * np.log10(np.maximum(mag, 1e-6))
            cols.append(db)
        mat = np.stack(cols, axis=1)[::-1, :]
        vmin, vmax = np.percentile(mat, 10), max(np.percentile(mat, 99.5), -20.0)
        norm = np.clip((mat - vmin) / max(vmax - vmin, 1.0), 0.0, 1.0)
        # Clean heatmap palette (dark navy -> cyan -> gold -> white)
        r = np.clip(norm * 1.6 - 0.3, 0, 1) * 255
        g = np.clip(norm * 1.4 - 0.1, 0, 1) * 235
        b = np.clip(0.25 + norm * 1.1, 0, 1) * 255
        rgb = np.stack([r, g, b], axis=-1).astype("uint8")
        Image.fromarray(rgb, mode="RGB").save(out_png)
        return out_png.as_posix()
    except Exception:
        return None


def probe_audio(
    project: pathlib.Path,
    out_dir: Optional[pathlib.Path] = None,
    spectrograms: int = 4,
) -> Dict[str, Any]:
    if not project.exists():
        return {"sensor": "audio", "status": "missing_project"}

    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")
    out = out_dir or pathlib.Path(tempfile.mkdtemp(prefix="my_agents_audio_"))
    out.mkdir(parents=True, exist_ok=True)

    files = _iter_files(project)
    audio_files = [p for p in files if p.suffix.lower() in AUDIO_EXTS]

    # Scan code & scenes for audio references
    code_text_chunks: List[str] = []
    referenced_basenames: set[str] = set()
    missing_refs: List[str] = []
    audio_ref_re = re.compile(r'[\'"]([^\'"]+\.(?:wav|ogg|mp3|flac|m4a))[\'"]', re.IGNORECASE)
    existing_rels = {_rel(p, project).lower() for p in audio_files}
    existing_names = {p.name.lower() for p in audio_files}

    for p in files:
        if p.suffix.lower() in (CODE_EXTS | SCENE_EXTS) and p.stat().st_size <= 2_500_000:
            txt = p.read_text(encoding="utf-8", errors="ignore")
            code_text_chunks.append(txt)
            for m in audio_ref_re.finditer(txt):
                raw_ref = m.group(1).replace("res://", "").replace("\\", "/").lstrip("/")
                bname = pathlib.Path(raw_ref).name.lower()
                referenced_basenames.add(bname)
                if raw_ref.lower() not in existing_rels and bname not in existing_names:
                    missing_refs.append(f"{_rel(p, project)} -> {m.group(1)}")

    analyzed: List[Dict[str, Any]] = []
    issues: List[Dict[str, Any]] = []
    spec_paths: List[str] = []

    try:
        import numpy as np
        has_np = True
    except ImportError:
        has_np = False

    for ap in audio_files[:120]:
        rel = _rel(ap, project)
        item: Dict[str, Any] = {"file": rel, "bytes": ap.stat().st_size}
        if ffprobe_bin:
            try:
                pr = subprocess.run(
                    [ffprobe_bin, "-v", "error", "-show_entries", "stream=sample_rate,channels,duration", "-of", "json", str(ap)],
                    capture_output=True, text=True, timeout=8,
                )
                if pr.returncode == 0 and pr.stdout:
                    streams = json.loads(pr.stdout).get("streams", [])
                    if streams:
                        s0 = streams[0]
                        item["sample_rate"] = int(s0.get("sample_rate") or 0)
                        item["channels"] = int(s0.get("channels") or 0)
                        if s0.get("duration"):
                            item["duration_s"] = round(float(s0["duration"]), 3)
            except Exception:
                pass

        if has_np:
            arr, sr = _decode_pcm_mono_f32(ap, ffmpeg_bin)
            if arr is not None and len(arr) > 0 and sr > 0:
                item.setdefault("duration_s", round(len(arr) / float(sr), 3))
                item.setdefault("sample_rate", sr)
                peak = float(np.max(np.abs(arr)))
                rms = float(np.sqrt(np.mean(np.square(arr))))
                peak_db = round(20.0 * math.log10(max(peak, 1e-7)), 2)
                approx_lufs = round(20.0 * math.log10(max(rms, 1e-7)) - 0.691, 2)
                # Leading / trailing silence detection (-45 dBFS = 0.0056)
                nz = np.flatnonzero(np.abs(arr) > 0.0056)
                if len(nz) == 0:
                    lead_ms = round(len(arr) * 1000.0 / sr, 1)
                    trail_ms = lead_ms
                    silent_all = True
                else:
                    lead_ms = round(float(nz[0]) * 1000.0 / sr, 1)
                    trail_ms = round(float(len(arr) - 1 - nz[-1]) * 1000.0 / sr, 1)
                    silent_all = False
                seam_jump = round(float(abs(arr[0] - arr[-1])), 4)

                item.update({
                    "peak_db": peak_db,
                    "approx_lufs": approx_lufs,
                    "leading_silence_ms": lead_ms,
                    "trailing_silence_ms": trail_ms,
                    "loop_seam_delta": seam_jump,
                })

                is_sfx = item.get("duration_s", 99) <= 4.0 and not any(k in rel.lower() for k in ("music", "bgm", "ambient", "loop"))
                if silent_all or approx_lufs < -50.0:
                    issues.append({"file": rel, "issue": "SILENT_AUDIO", "detail": f"approx_lufs={approx_lufs} dB"})
                if peak_db >= -0.15:
                    issues.append({"file": rel, "issue": "CLIPPING_PEAK", "detail": f"peak={peak_db} dBFS (risk of distortion)"})
                if is_sfx and lead_ms > 45.0:
                    issues.append({"file": rel, "issue": "SFX_LEADING_DELAY", "detail": f"{lead_ms} ms dead silence before impact"})
                if ("loop" in rel.lower() or "bgm" in rel.lower() or "ambient" in rel.lower()) and seam_jump > 0.08:
                    issues.append({"file": rel, "issue": "LOOP_CLICK_SEAM", "detail": f"boundary jump={seam_jump}"})

                if len(spec_paths) < spectrograms:
                    sp = _render_spectrogram_png(arr, sr, out / f"spec_{len(spec_paths):02d}_{ap.stem}.png")
                    if sp:
                        spec_paths.append(sp)
                        item["spectrogram_png"] = sp

        analyzed.append(item)

    orphans = [_rel(p, project) for p in audio_files if p.name.lower() not in referenced_basenames and referenced_basenames]

    return {
        "sensor": "audio",
        "status": "ok",
        "total_audio_files": len(audio_files),
        "analyzed_count": len(analyzed),
        "issues_detected": issues[:40],
        "missing_code_audio_refs": sorted(set(missing_refs))[:30],
        "orphan_audio_files_sample": orphans[:30],
        "spectrograms": spec_paths,
        "measurements_sample": analyzed[:35],
    }


# ---------------------------------------------------------------------------
# 3. MESH & RIG SENSOR (3D X-Ray: GLB/GLTF/OBJ triangles, bbox, grounding pivot, bones, animations, textures)
# ---------------------------------------------------------------------------

def _inspect_gltf_json(g: Dict[str, Any]) -> Dict[str, Any]:
    accessors = g.get("accessors", [])
    meshes = g.get("meshes", [])
    tri_total = 0
    vert_total = 0
    min_pt = [float("inf"), float("inf"), float("inf")]
    max_pt = [float("-inf"), float("-inf"), float("-inf")]

    for m in meshes:
        for prim in m.get("primitives", []):
            attrs = prim.get("attributes", {})
            pos_idx = attrs.get("POSITION")
            if pos_idx is not None and 0 <= pos_idx < len(accessors):
                acc = accessors[pos_idx]
                cnt = int(acc.get("count", 0))
                vert_total += cnt
                amn, amx = acc.get("min"), acc.get("max")
                if isinstance(amn, list) and len(amn) >= 3 and isinstance(amx, list) and len(amx) >= 3:
                    for k in range(3):
                        min_pt[k] = min(min_pt[k], float(amn[k]))
                        max_pt[k] = max(max_pt[k], float(amx[k]))
                idx_acc = prim.get("indices")
                if idx_acc is not None and 0 <= idx_acc < len(accessors):
                    tri_total += int(accessors[idx_acc].get("count", 0)) // 3
                else:
                    tri_total += cnt // 3

    skins = g.get("skins", [])
    bone_count = sum(len(s.get("joints", [])) for s in skins)
    anims_out = []
    for an in g.get("animations", []):
        dur = 0.0
        for samp in an.get("samplers", []):
            in_idx = samp.get("input")
            if in_idx is not None and 0 <= in_idx < len(accessors):
                mx = accessors[in_idx].get("max")
                if isinstance(mx, list) and mx:
                    dur = max(dur, float(mx[0]))
        anims_out.append({"name": an.get("name") or "unnamed", "channels": len(an.get("channels", [])), "duration_s": round(dur, 3)})

    out: Dict[str, Any] = {
        "mesh_count": len(meshes),
        "vertices": vert_total,
        "triangles": tri_total,
        "materials": len(g.get("materials", [])),
        "bones": bone_count,
        "animation_count": len(anims_out),
        "animations": anims_out[:20],
    }
    if min_pt[0] != float("inf"):
        out["bbox_size_m"] = [round(max_pt[i] - min_pt[i], 3) for i in range(3)]
        out["ground_min_y"] = round(min_pt[1], 4)
        if abs(min_pt[1]) > 0.12:
            out["pivot_warning"] = "FLOATING" if min_pt[1] > 0 else "BURIED_BELOW_Y0"
    return out


def _inspect_glb(path: pathlib.Path) -> Dict[str, Any]:
    with path.open("rb") as fh:
        hdr = fh.read(20)
        if len(hdr) < 20:
            return {"error": "truncated_glb"}
        magic, _ver, _total_len, chunk_len, chunk_type = struct.unpack("<IIIII", hdr)
        if magic != 0x46546C67 or chunk_type != 0x4E4F534A:
            return {"error": "invalid_glb_header"}
        raw_json = fh.read(chunk_len)
    return _inspect_gltf_json(json.loads(raw_json.decode("utf-8", errors="ignore")))


def _inspect_obj(path: pathlib.Path) -> Dict[str, Any]:
    verts = 0
    tris = 0
    min_y = float("inf")
    max_y = float("-inf")
    with path.open("r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if line.startswith("v "):
                parts = line.split()
                if len(parts) >= 4:
                    verts += 1
                    y = float(parts[2])
                    min_y = min(min_y, y)
                    max_y = max(max_y, y)
            elif line.startswith("f "):
                corners = len(line.split()) - 1
                tris += max(1, corners - 2)
    out: Dict[str, Any] = {"vertices": verts, "triangles": tris}
    if min_y != float("inf"):
        out["height_m"] = round(max_y - min_y, 3)
        out["ground_min_y"] = round(min_y, 4)
    return out


def probe_mesh(project: pathlib.Path) -> Dict[str, Any]:
    if not project.exists():
        return {"sensor": "mesh", "status": "missing_project"}
    files = _iter_files(project)
    mesh_files = [p for p in files if p.suffix.lower() in MESH_EXTS]
    img_files = [p for p in files if p.suffix.lower() in IMG_EXTS]
    rbxlx_files = [p for p in files if p.suffix.lower() == ".rbxlx"]

    models: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []

    for mp in mesh_files[:100]:
        rel = _rel(mp, project)
        suf = mp.suffix.lower()
        entry: Dict[str, Any] = {"file": rel, "kb": round(mp.stat().st_size / 1024.0, 1)}
        try:
            if suf == ".glb":
                entry.update(_inspect_glb(mp))
            elif suf == ".gltf":
                entry.update(_inspect_gltf_json(json.loads(mp.read_text(encoding="utf-8", errors="ignore"))))
            elif suf == ".obj" and mp.stat().st_size <= 15_000_000:
                entry.update(_inspect_obj(mp))
        except Exception as exc:
            entry["parse_error"] = str(exc)

        if entry.get("triangles", 0) > 45000:
            warnings.append({"file": rel, "issue": "HIGH_POLY_MODEL", "triangles": entry["triangles"]})
        if entry.get("pivot_warning"):
            warnings.append({"file": rel, "issue": entry["pivot_warning"], "ground_min_y": entry.get("ground_min_y")})
        models.append(entry)

    # Roblox .rbxlx mesh/rig inventory
    rbxlx_summary = []
    for rp in rbxlx_files[:5]:
        if rp.stat().st_size <= 40_000_000:
            txt = rp.read_text(encoding="utf-8", errors="ignore")
            rbxlx_summary.append({
                "file": _rel(rp, project),
                "mesh_parts": len(re.findall(r'class="MeshPart"', txt)),
                "parts": len(re.findall(r'class="Part"', txt)),
                "animations": len(re.findall(r'class="Animation"|class="KeyframeSequence"', txt)),
                "motor6d_joints": len(re.findall(r'class="Motor6D"', txt)),
            })

    # Texture resolution & VRAM inspection
    tex_warnings: List[Dict[str, Any]] = []
    total_vram_mb = 0.0
    try:
        from PIL import Image
        for ip in img_files[:250]:
            if ip.suffix.lower() in {".dds", ".ktx2"}:
                continue
            try:
                with Image.open(ip) as im:
                    w, h = im.size
                    vram_mb = (w * h * 4) / (1024.0 * 1024.0)
                    total_vram_mb += vram_mb
                    rel = _rel(ip, project)
                    if w > 2048 or h > 2048:
                        tex_warnings.append({"file": rel, "issue": "OVERSIZED_TEXTURE", "size": f"{w}x{h}", "vram_mb": round(vram_mb, 1)})
            except Exception:
                pass
    except ImportError:
        pass

    models.sort(key=lambda x: x.get("triangles", 0), reverse=True)
    return {
        "sensor": "mesh",
        "status": "ok",
        "total_3d_files": len(mesh_files),
        "total_texture_files": len(img_files),
        "estimated_uncompressed_tex_vram_mb": round(total_vram_mb, 1),
        "mesh_warnings": warnings[:35],
        "texture_warnings": tex_warnings[:25],
        "rbxlx_3d_summary": rbxlx_summary,
        "top_models": models[:35],
    }


# ---------------------------------------------------------------------------
# 4. PERF SENSOR (Stopwatch & Profiler: hotloops, VRAM/asset weight, scene complexity)
# ---------------------------------------------------------------------------

HOTLOOP_PATTERNS = [
    ("PER_FRAME_HOOK", re.compile(r"\b(_process|_physics_process|RenderStepped|Heartbeat|Stepped|requestAnimationFrame|void\s+Update\s*\(|TickComponent)\b")),
    ("DYNAMIC_SPAWN_CALL", re.compile(r"\b(\.instantiate\s*\(|Instance\.new\s*\(|Object\.Instantiate|SpawnActor)\b")),
    ("SCENE_WIDE_SEARCH", re.compile(r"\b(get_nodes_in_group|find_child|GetDescendants|FindObjectsOfType|GameObject\.Find|querySelectorAll)\b")),
]


def probe_perf(project: pathlib.Path) -> Dict[str, Any]:
    if not project.exists():
        return {"sensor": "perf", "status": "missing_project"}
    files = _iter_files(project)
    heaviest_files = sorted(files, key=lambda p: p.stat().st_size, reverse=True)[:15]

    hotpath_risks: List[Dict[str, Any]] = []
    for p in files:
        if p.suffix.lower() not in CODE_EXTS or p.stat().st_size > 1_500_000:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if not HOTLOOP_PATTERNS[0][1].search(txt):
            continue
        lines = txt.splitlines()
        rel = _rel(p, project)
        in_hot = False
        hot_start = 0
        for idx, ln in enumerate(lines, 1):
            if HOTLOOP_PATTERNS[0][1].search(ln):
                in_hot = True
                hot_start = idx
            elif in_hot and idx - hot_start > 55:
                in_hot = False
            if in_hot:
                for label, pat in HOTLOOP_PATTERNS[1:]:
                    if pat.search(ln):
                        hotpath_risks.append({"file_line": f"{rel}:{idx}", "risk": label, "code": ln.strip()[:110]})

    scene_stats: List[Dict[str, Any]] = []
    for sp in [p for p in files if p.suffix.lower() in SCENE_EXTS][:40]:
        if sp.stat().st_size > 35_000_000:
            continue
        txt = sp.read_text(encoding="utf-8", errors="ignore")
        nodes = len(re.findall(r'^\[node\s|<Item\s+class=', txt, re.MULTILINE))
        shadows = len(re.findall(r'shadow_enabled\s*=\s*true|<bool name="Shadows">true</bool>', txt))
        scene_stats.append({"scene": _rel(sp, project), "nodes": nodes, "shadow_lights": shadows, "kb": round(sp.stat().st_size / 1024.0, 1)})
    scene_stats.sort(key=lambda x: x["nodes"], reverse=True)

    return {
        "sensor": "perf",
        "status": "ok",
        "total_project_files": len(files),
        "heaviest_assets": [{"file": _rel(p, project), "mb": round(p.stat().st_size / (1024.0 * 1024.0), 2)} for p in heaviest_files],
        "per_frame_hotloop_risks": hotpath_risks[:35],
        "heaviest_scenes": scene_stats[:20],
    }


# ---------------------------------------------------------------------------
# 5. L10N & FONT GLYPH SENSOR (Pure-Python TTF/OTF cmap Unicode checker + translation audit)
# ---------------------------------------------------------------------------

def _parse_ttf_codepoints(font_path: pathlib.Path) -> set[int]:
    """Pure-Python OpenType/TrueType cmap Format 4 & Format 12 Unicode codepoint extractor."""
    cps: set[int] = set()
    data = font_path.read_bytes()
    if len(data) < 12:
        return cps
    num_tables = struct.unpack_from(">H", data, 4)[0]
    cmap_off = 0
    for i in range(num_tables):
        off = 12 + i * 16
        if off + 16 > len(data):
            break
        tag, _csum, t_off, _t_len = struct.unpack_from(">4sIII", data, off)
        if tag == b"cmap":
            cmap_off = t_off
            break
    if not cmap_off or cmap_off + 4 > len(data):
        return cps

    _ver, num_sub = struct.unpack_from(">HH", data, cmap_off)
    sub_offsets = []
    for i in range(num_sub):
        rec = cmap_off + 4 + i * 8
        if rec + 8 > len(data):
            break
        plat, _enc, sub_rel = struct.unpack_from(">HHI", data, rec)
        if plat in (0, 3):  # Unicode or Windows Unicode
            sub_offsets.append(cmap_off + sub_rel)

    for soff in sub_offsets:
        if soff + 4 > len(data):
            continue
        fmt = struct.unpack_from(">H", data, soff)[0]
        if fmt == 4 and soff + 14 <= len(data):
            seg_count = struct.unpack_from(">H", data, soff + 6)[0] // 2
            end_off = soff + 14
            start_off = end_off + 2 * seg_count + 2
            if start_off + 2 * seg_count > len(data):
                continue
            for s in range(seg_count):
                ec = struct.unpack_from(">H", data, end_off + 2 * s)[0]
                sc = struct.unpack_from(">H", data, start_off + 2 * s)[0]
                if sc == 0xFFFF:
                    break
                for cp in range(sc, min(ec + 1, 0x3000)):
                    cps.add(cp)
        elif fmt == 12 and soff + 16 <= len(data):
            n_groups = struct.unpack_from(">I", data, soff + 12)[0]
            g_off = soff + 16
            for g in range(min(n_groups, 10000)):
                pos = g_off + g * 12
                if pos + 12 > len(data):
                    break
                sc, ec, _gid = struct.unpack_from(">III", data, pos)
                for cp in range(sc, min(ec + 1, sc + 4096)):
                    if cp <= 0x3000:
                        cps.add(cp)
    return cps


def probe_l10n(project: pathlib.Path) -> Dict[str, Any]:
    if not project.exists():
        return {"sensor": "l10n", "status": "missing_project"}
    files = _iter_files(project)
    fonts = [p for p in files if p.suffix.lower() in FONT_EXTS]

    ka_mkhedruli = set(range(0x10D0, 0x10F1))  # ა..ჰ
    ka_mtavruli = set(range(0x1C90, 0x1CB1))   # Ა..Ჰ
    latin_basic = set(range(0x0041, 0x007B))

    font_reports = []
    for fp in fonts[:40]:
        rel = _rel(fp, project)
        try:
            cps = _parse_ttf_codepoints(fp)
            ka_cov = round(len(cps & ka_mkhedruli) / float(len(ka_mkhedruli)) * 100.0, 1)
            mt_cov = round(len(cps & ka_mtavruli) / float(len(ka_mtavruli)) * 100.0, 1)
            lat_cov = round(len(cps & latin_basic) / float(len(latin_basic)) * 100.0, 1)
            font_reports.append({
                "font": rel,
                "georgian_mkhedruli_pct": ka_cov,
                "georgian_mtavruli_pct": mt_cov,
                "latin_pct": lat_cov,
                "tofu_box_risk_ka": ka_cov < 100.0,
            })
        except Exception as exc:
            font_reports.append({"font": rel, "error": str(exc)})

    l10n_files = [
        _rel(p, project) for p in files
        if p.suffix.lower() in {".po", ".pot", ".csv", ".tsv"}
        or any(k in p.name.lower() for k in ("locale", "l10n", "i18n", "lang", "translation", "strings"))
    ]

    return {
        "sensor": "l10n",
        "status": "ok",
        "fonts_checked": len(font_reports),
        "font_glyph_coverage": font_reports,
        "localization_files": l10n_files[:40],
    }


# ---------------------------------------------------------------------------
# 6. SIM & NET SENSOR (Economy/Combat Tables, Save Paths & Remote Authority Scanner)
# ---------------------------------------------------------------------------

ECON_RE = re.compile(
    r"\b(cost|price|gold|coin|cash|money|reward|income|upkeep|damage|dmg|hp|health|cooldown|xp)\b\s*[:=]\s*(-?\d+(?:\.\d+)?)",
    re.IGNORECASE,
)
REMOTE_RE = re.compile(r"\b(RemoteEvent|RemoteFunction|OnServerEvent|OnServerInvoke|@rpc|rpc_id|ENetMultiplayerPeer|WebSocketPeer)\b")
SAVE_RE = re.compile(r"\b(GetDataStore|SetAsync|UpdateAsync|FileAccess\.open|user://|localStorage|PlayerPrefs|SaveGame)\b")


def probe_sim(project: pathlib.Path) -> Dict[str, Any]:
    if not project.exists():
        return {"sensor": "sim", "status": "missing_project"}
    files = _iter_files(project)
    econ_samples: List[Dict[str, Any]] = []
    remote_points: List[Dict[str, Any]] = []
    save_points: List[Dict[str, Any]] = []

    for p in files:
        if p.suffix.lower() not in (CODE_EXTS | {".json", ".tres", ".cfg", ".rbxlx"}) or p.stat().st_size > 2_000_000:
            continue
        rel = _rel(p, project)
        lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
        for idx, ln in enumerate(lines, 1):
            if len(econ_samples) < 80 and p.suffix.lower() != ".rbxlx":
                for m in ECON_RE.finditer(ln):
                    econ_samples.append({"file_line": f"{rel}:{idx}", "key": m.group(1), "val": float(m.group(2)), "context": ln.strip()[:100]})
            if len(remote_points) < 50 and REMOTE_RE.search(ln):
                remote_points.append({"file_line": f"{rel}:{idx}", "code": ln.strip()[:110]})
            if len(save_points) < 50 and SAVE_RE.search(ln):
                save_points.append({"file_line": f"{rel}:{idx}", "code": ln.strip()[:110]})

    return {
        "sensor": "sim",
        "status": "ok",
        "economy_combat_constants_sample": econ_samples,
        "network_rpc_remote_endpoints": remote_points,
        "save_persistence_touchpoints": save_points,
    }


# ---------------------------------------------------------------------------
# AUTO DISPATCH BY SPECIALIST TAG
# ---------------------------------------------------------------------------

TAG_TO_SENSORS: Dict[str, Tuple[str, ...]] = {
    "VERA": ("perf",),
    "QUINN": ("perf", "sim"),
    "APEX": ("perf", "mesh"),
    "CTRL": ("vision",),
    "DASH": ("sim",),
    "ROAM": ("vision",),
    "HUD": ("vision", "l10n"),
    "LOGAN": ("sim",),
    "MIND": ("sim", "perf"),
    "MUSE": ("vision",),
    "MESH": ("mesh", "vision"),
    "ANIM": ("mesh", "vision"),
    "VFX": ("vision", "perf"),
    "ECHO": ("audio",),
    "LORE": ("l10n",),
    "NET": ("sim",),
    "PULSE": ("vision", "l10n"),
    "BLIND": ("vision", "audio"),
    "FORGE": ("perf", "l10n", "mesh"),
    "KINETIC": ("vision", "audio", "perf"),
    "CHIEF": ("perf", "audio", "mesh", "l10n", "sim"),
}


def run_auto_for_tag(project: pathlib.Path, tag: str, out_dir: Optional[pathlib.Path] = None) -> Dict[str, Any]:
    t = (tag or "").upper()
    domains = TAG_TO_SENSORS.get(t, ("perf",))
    bundle: Dict[str, Any] = {"tag": t, "project": project.as_posix(), "sensors": {}}
    for dom in domains:
        if dom == "vision":
            bundle["sensors"]["vision"] = probe_vision(project, mode="scan", out_dir=out_dir)
        elif dom == "audio":
            bundle["sensors"]["audio"] = probe_audio(project, out_dir=out_dir)
        elif dom == "mesh":
            bundle["sensors"]["mesh"] = probe_mesh(project)
        elif dom == "perf":
            bundle["sensors"]["perf"] = probe_perf(project)
        elif dom == "l10n":
            bundle["sensors"]["l10n"] = probe_l10n(project)
        elif dom == "sim":
            bundle["sensors"]["sim"] = probe_sim(project)
    return bundle


def main(argv: Optional[List[str]] = None) -> None:
    ap = argparse.ArgumentParser(prog="python -m my_agents.sensors")
    ap.add_argument("sensor", choices=("vision", "audio", "mesh", "perf", "l10n", "sim", "auto"))
    ap.add_argument("--project", type=pathlib.Path, default=pathlib.Path("."))
    ap.add_argument("--out", type=pathlib.Path, default=None)
    ap.add_argument("--tag", type=str, default="CHIEF")
    ap.add_argument("--mode", choices=("scan", "desktop", "video", "godot"), default="scan")
    ap.add_argument("--burst", type=int, default=4)
    ap.add_argument("--interval-ms", type=int, default=140)
    ap.add_argument("--video", type=pathlib.Path, default=None)
    ap.add_argument("--spectrograms", type=int, default=4)
    args = ap.parse_args(argv)

    if args.sensor == "vision":
        data = probe_vision(args.project, mode=args.mode, out_dir=args.out, burst=args.burst, interval_ms=args.interval_ms, video_path=args.video)
    elif args.sensor == "audio":
        data = probe_audio(args.project, out_dir=args.out, spectrograms=args.spectrograms)
    elif args.sensor == "mesh":
        data = probe_mesh(args.project)
    elif args.sensor == "perf":
        data = probe_perf(args.project)
    elif args.sensor == "l10n":
        data = probe_l10n(args.project)
    elif args.sensor == "sim":
        data = probe_sim(args.project)
    else:
        data = run_auto_for_tag(args.project, args.tag, out_dir=args.out)

    json.dump(data, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
