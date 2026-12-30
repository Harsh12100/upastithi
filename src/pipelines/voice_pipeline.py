
import io

import librosa
import numpy as np
import streamlit as st
import torch

from resemblyzer import VoiceEncoder, preprocess_wav


# Workaround for the PyTorch CPU LSTM primitive error.
torch.backends.mkldnn.enabled = False


@st.cache_resource
def load_voice_encoder():
    # Keep voice registration and attendance inference on CPU.
    return VoiceEncoder(device="cpu")


def get_voice_embedding(audio_bytes):
    audio, sr = _decode_audio(audio_bytes)

    if len(audio) < sr:
        raise ValueError(
            "Recording is too short. Record at least one second of clear speech."
        )

    encoder = load_voice_encoder()

    wav = preprocess_wav(audio, source_sr=sr)

    if len(wav) == 0:
        raise ValueError(
            "No speech audio was found. Try recording again in a quiet place."
        )

    embedding = encoder.embed_utterance(wav)

    return embedding.astype(np.float32).tolist()


def _decode_audio(audio_bytes):
    if not audio_bytes:
        raise ValueError(
            "The recording is empty. Record your voice and try again."
        )

    try:
        import soundfile as sf

        audio, sr = sf.read(
            io.BytesIO(audio_bytes),
            dtype="float32",
            always_2d=True
        )

    except Exception as exc:
        raise ValueError(
            f"Could not read the recording ({exc}). Please record it again."
        ) from exc

    if audio.size == 0 or sr <= 0:
        raise ValueError(
            "The recording contains no usable audio. Please record it again."
        )

    # Convert stereo audio to mono.
    audio = np.mean(audio, axis=1).astype(
        np.float32,
        copy=False
    )

    # Resample to 16 kHz.
    if sr != 16000:
        audio = librosa.resample(
            audio,
            orig_sr=sr,
            target_sr=16000
        )
        sr = 16000

    return audio, sr


def identify_speaker(new_embedding, candidates_dict, threshold=0.65):
    if new_embedding is None or not candidates_dict:
        return None, 0.0

    best_sid = None
    best_score = -1.0

    for sid, stored_embedding in candidates_dict.items():

        if stored_embedding is None:
            continue

        stored_embedding = np.asarray(
            stored_embedding,
            dtype=np.float32
        )

        if stored_embedding.shape != new_embedding.shape:
            continue

        similarity = float(
            np.dot(new_embedding, stored_embedding)
        )

        if similarity > best_score:
            best_score = similarity
            best_sid = sid

    if best_score >= threshold:
        return best_sid, best_score

    return None, best_score


def process_bulk_audio(audio_bytes, candidates_dict, threshold=0.65):
    audio, sr = _decode_audio(audio_bytes)

    if len(audio) < sr:
        raise ValueError(
            "Recording is too short. Please record at least one second of classroom audio."
        )

    encoder = load_voice_encoder()

    # Detect speech segments.
    segments = librosa.effects.split(
        audio,
        top_db=30
    )

    identified_results = {}

    for start, end in segments:

        if (end - start) < sr * 0.5:
            continue

        wav = preprocess_wav(
            audio[start:end],
            source_sr=sr
        )

        if len(wav) == 0:
            continue

        embedding = encoder.embed_utterance(wav)

        sid, score = identify_speaker(
            embedding,
            candidates_dict,
            threshold
        )

        if sid is not None:
            if (
                sid not in identified_results
                or score > identified_results[sid]
            ):
                identified_results[sid] = score

    return identified_results
