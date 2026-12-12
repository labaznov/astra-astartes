"""Check the actual print so the editor can run these tests before encoding."""

import json
import subprocess
import unittest
import wave
from pathlib import Path

import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe
from sound import score


def ledger():
    return json.loads((Path(__file__).resolve().parents[1] / "cues.json").read_text())


def stem(source, seed):
    cues = ledger()
    result = np.zeros((864000, 2))
    times = {key: np.asarray(value) / cues["fps"] for key, value in cues.items()}
    times["directions"] = np.sign(.235 * np.sin(np.floor(np.array(cues["shots"]) * .784) * 2.1) + .035)
    source(result, np.random.default_rng(seed), times)
    return result


def master():
    return wave.open(str(Path(__file__).with_name("mix.wav")), "rb")


def samples():
    with master() as stream:
        return np.frombuffer(stream.readframes(stream.getnframes()), "<i2").reshape(-1, 2) / 32768


def orchestra():
    return wave.open(str(Path(__file__).with_name("music.wav")), "rb")


def music():
    with orchestra() as stream:
        return np.frombuffer(stream.readframes(stream.getnframes()), "<i2").reshape(-1, 2) / 32768


def prominence(pcm, time, pitch):
    """Measure the low orchestral voices in a one-second analysis window."""
    offset = round(48000 * time)
    window = pcm[offset:offset + 48000] * np.hanning(48000)[:, None]
    energy = (np.abs(np.fft.rfft(window, axis=0))**2).sum(axis=1)
    centre = round(440 * 2**((pitch - 69) / 12))
    return energy[centre - 3:centre + 4].sum() / energy[94:380].sum()


def attacks(group, passing=False):
    cues = ledger()
    times = (np.array(cues[group]) + (cues["pass"] if passing else 0)) * 48000 // cues["fps"]
    treble = np.diff(samples(), axis=0)
    return np.array([
        np.std(treble[t:t + 700]) / np.std(treble[t - 1300:t - 600]) for t in times
    ])


def pressure(low, high):
    """Stereo RMS in the first 100 ms of every pictured impact, 10 Hz bins."""
    pcm = samples()
    cues = ledger()
    times = np.array(cues["shots"]) * 48000 // cues["fps"]
    windows = np.stack([pcm[t:t + 4800] for t in times])
    energy = np.abs(np.fft.rfft(windows, axis=1))**2
    return np.sqrt(2 * energy[:, low:high].sum(axis=1).mean(axis=1)) / 4800


def codec(arguments, data):
    """Run the same AAC encoder as the picture pipeline entirely in memory."""
    return subprocess.run(
        [get_ffmpeg_exe(), "-loglevel", "error", "-threads", "1", *arguments, "pipe:1"],
        input=data, capture_output=True, check=True, timeout=10,
    ).stdout


# Measure spec §5 on the delivered WAV, independently of generator internals.
class Soundtrack(unittest.TestCase):
    def test_encoded_impact_peaks_stay_below_full_scale(self):
        """§25. Allow for AAC overshoot including reconstructed peaks at 4×."""
        encoded = codec(["-i", "pipe:0", "-c:a", "aac", "-b:a", "256k", "-f", "adts"],
                        Path(__file__).with_name("mix.wav").read_bytes())
        decoded = codec(["-f", "aac", "-i", "pipe:0", "-ar", "192000", "-f", "f32le"], encoded)
        self.assertLess(np.abs(np.frombuffer(decoded, "<f4")).max(), .98)

    def test_all_impacts_carry_deep_percussive_weight(self):
        """§25. V4 30–80 Hz median .12901 and minimum .10000, 11 cues."""
        bass = pressure(3, 9)
        self.assertTrue(len(bass) == 11 and bass.min() > .135 and np.median(bass) > .195, bass)

    def test_the_body_projects_above_the_subwoofer_range(self):
        """§25. Improve on V4 110–320 Hz median .12807 for small speakers."""
        self.assertGreater(np.median(pressure(11, 33)), .145)

    def test_the_last_impact_leaves_a_decaying_stereo_trail(self):
        """§25. V4 isolated stereo difference after 600 ms was .00707."""
        start = ledger()["shots"][-1] * 48000 // ledger()["fps"]
        width = np.diff(stem(score.action, 124)[start:], axis=1)
        self.assertTrue(width[14880:26400].std() > width[28800:43200].std() > .017
                        and width[62400:].std() < .008)

    def test_the_walk_continues_through_the_title(self):
        """§23,25. All 24 contacts rise above the bed as the score fades."""
        heels = attacks("steps")
        self.assertTrue(len(heels) == 24 and heels[-4:].min() > 1.15, heels)

    def test_isolated_score_matches_edit(self):
        """§14,17. The editor can exchange stems including the final three-second hold."""
        with orchestra() as stream:
            self.assertEqual(stream.getparams()[:5], (2, 2, 48000, 864000, "NONE"))

    def test_orchestra_has_clean_stereo_headroom(self):
        """§14. Music is a full stereo print with coding margin."""
        pcm = music()
        self.assertTrue(np.diff(pcm, axis=1).std() > .019 and np.abs(pcm).max() < .84)

    def test_the_first_low_voices_fall_by_a_semitone(self):
        """§15. E flat to D must sound clearly through the storm, with a second statement."""
        pcm = samples()
        notes = [(.32, 51), (1.89, 50), (5.79, 51), (7.07, 50)]
        self.assertGreater(min(prominence(pcm, *note) for note in notes), .051)

    def test_the_title_retains_an_unresolved_minor_second(self):
        """§15. The low D and E flat rub against one another through the final title."""
        pcm = samples()
        notes = [(12.86, 50), (12.86, 51), (13.94, 50), (13.94, 51)]
        self.assertGreater(min(prominence(pcm, *note) for note in notes), .045)

    def test_the_score_stays_low_without_a_high_fanfare(self):
        """§15. Low voices dominate both the opening and the title."""
        rows = music()[:720000].reshape(5, 144000, 2)
        energy = (np.abs(np.fft.rfft(rows, axis=1))**2).sum(axis=2)
        self.assertGreater(np.min(energy[:, 75:780].sum(axis=1) / energy[:, 780:].sum(axis=1)), 2)

    def test_both_tracks_decay_during_the_final_walk(self):
        """§17,25. Three seconds of sound diminish to a zero endpoint."""
        for pcm in (samples(), music()):
            tail = pcm[720000:].reshape(3, 48000, 2).std(axis=(1, 2))
            self.assertTrue(tail[0] > tail[1] > tail[2] > .001 and not pcm[-1].any(), tail)

    def test_the_orchestra_builds_into_the_logo(self):
        """§14,15. The title chord has more weight than the opening call, before the decay."""
        pcm = music()
        self.assertGreater(pcm[600000:691200].std() / pcm[:92000].std(), 1.15)

    def test_all_heel_attacks_survive_the_score(self):
        """§14. Even contacts under a swell must rise above the previous treble bed."""
        self.assertGreater(np.min(attacks("steps")), 1.0)

    def test_format_matches_the_edit(self):
        """§1,5,17. Fifteen seconds of action and three of decay at 48 kHz stereo PCM16."""
        with master() as stream:
            self.assertEqual(stream.getparams()[:5], (2, 2, 48000, 864000, "NONE"))

    def test_spray_does_not_break_into_loud_individual_drops(self):
        """§5. Check the crest of two-millisecond treble windows in the weather stem."""
        air = stem(score.rain, 451)
        edge = np.diff(air, axis=0, prepend=air[:1]).reshape(-1, 96, 2)
        energy = edge.std(axis=1)
        self.assertLess(energy.max() / np.median(energy), 3.8)

    def test_armour_does_not_squeak_or_chime(self):
        """§5. No strong isolated line in the upper spectrum of the movement stem."""
        shifts = stem(score.movement, 191).reshape(-1, 2400, 2)
        bins = np.abs(np.fft.rfft(shifts * np.hanning(2400)[None, :, None], axis=1))**2
        upper = bins[:, 30:]
        self.assertLess((upper.max(axis=1) / (upper.sum(axis=1) + 1e-8)).max(), .25)

    def test_boot_scuffs_change_colour_on_the_approach(self):
        """§5. Heel-to-sole brightness varies by at least 5 dB before the lift."""
        feet = stem(score.movement, 191)
        cues = ledger()
        starts = [frame * 48000 // cues["fps"] for frame in cues["steps"] if frame < cues["raise"][0]]
        contacts = np.array([feet[t:t + 16800] for t in starts])
        ratio = np.diff(contacts, axis=1).std(axis=(1, 2)) / contacts.std(axis=(1, 2))
        self.assertGreater(np.ptp(20 * np.log10(ratio)), 5)

    def test_tail_dies_away_before_the_cut(self):
        """§1,5,17. Release the tail within frame 431, not the last moving frame."""
        self.assertLess(np.abs(samples()[-240:]).max(), .001)

    def test_the_print_has_encoding_headroom(self):
        """§5. No clipped samples, including transient peaks."""
        self.assertLess(np.abs(samples()).max(), 0.94)

    def test_interpolated_peaks_leave_room_for_aac(self):
        """§5. Leave 1.5 dB for codec overshoot, including between samples."""
        x = samples()
        halfway = (9 * (x[1:-2] + x[2:-1]) - x[:-3] - x[3:]) / 16
        self.assertLess(np.max(np.abs(halfway)), 10 ** (-1.5 / 20))

    def test_weather_fills_both_channels_throughout_the_cut(self):
        """§5. No silent quarter seconds in either channel."""
        self.assertGreater(samples().reshape(-1, 12000, 2).std(axis=1).min(), 0.001)

    def test_the_environment_has_spatial_detail(self):
        """§5. Rain, score and flybys have stereo width in every scene."""
        self.assertGreater(np.diff(samples(), axis=1).reshape(8, -1).std(axis=1).min(), 0.005)

    def test_steps_fall_on_the_walk_cycle(self):
        """§4–5. Most heel contacts increase attack energy on the marked frame."""
        self.assertGreater(np.median(attacks("steps")), 1.18)

    def test_bursts_punctuate_the_marked_frames(self):
        """§4–5. The exchange has clear transients at each pictured flash."""
        self.assertGreater(np.min(attacks("shots")), 1.35)

    def test_flybys_follow_the_flash(self):
        """§4–5. Passage beyond the lens creates a second group of transients."""
        self.assertGreater(np.median(attacks("shots", passing=True)), 1.3)

    def test_each_pass_sounds_on_the_pictured_side(self):
        """§2,4,5. The brighter channel agrees with all outgoing paths."""
        cues = ledger()
        shots = np.array(cues["shots"])
        times = (shots + cues["pass"]) * 48000 // cues["fps"]
        expected = np.sign(.235 * np.sin(np.floor(shots * .784) * 2.1) + .035)
        high = np.diff(samples(), axis=0)
        pans = [np.diff(high[t:t + 540].std(axis=0))[0] for t in times]
        np.testing.assert_array_equal(np.sign(pans), expected)
