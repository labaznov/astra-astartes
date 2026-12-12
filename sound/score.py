"""March15. An 18-second stereo score and Foley generated from the picture clock."""

import json
import wave
from pathlib import Path

import numpy as np


RATE = 48000
ROOT = Path(__file__).resolve().parent
TAU = np.pi * 2


def clock(duration):
    return np.arange(round(duration * RATE)) / RATE


def smooth(x):
    bounded = x.clip(0, 1)
    return bounded * bounded * (3 - 2 * bounded)


def hit(t, decay, attack=0.0007):
    return smooth(t / attack) * np.exp(-t / decay) * smooth((t[-1] - t) / 0.012)


def noise(rng, t, low, high):
    """Band-limited turbulence with continuous skirts on either side."""
    length = 1 << (len(t) - 1).bit_length()
    f = np.fft.rfftfreq(length, 1 / RATE)
    spectrum = rng.standard_normal(len(f)) + 1j * rng.standard_normal(len(f))
    spectrum *= (1 - np.exp(-(f / low)**2)) / (1 + (f / high)**4)
    signal = np.fft.irfft(spectrum)[:len(t)]
    return signal / signal.std()


def place(bus, when, signal, pan=0):
    """Equal-power placement of mono material. Pan may change sample by sample."""
    start = round(when * RATE)
    window = bus[max(0, start):max(0, start + len(signal))]
    region = slice(max(0, -start), max(0, -start) + len(window))
    window[:, 0] += (signal * np.sqrt((1 - pan) / 2))[region]
    window[:, 1] += (signal * np.sqrt((1 + pan) / 2))[region]


def drift(rng, t, scale, depth):
    """Slowly varying density, with no cycle or single drop events."""
    nodes = np.arange(0, t[-1] + scale, scale)
    return np.interp(t, nodes, rng.uniform(1 - depth, 1 + depth, len(nodes)))


def rain(bus, rng, cues):
    """Interleaved curtains of rain crossing the lens in a crosswind."""
    t = np.arange(len(bus)) / RATE
    shoulder = np.exp(-((t - 2.8) / .64)**2)
    sheets = drift(rng, t, .74, .23) * drift(rng, t, .117, .1)
    for side in (-1, 1):
        field = drift(rng, t, .32, .19) * sheets
        wash = .019 * noise(rng, t, 450, 2850) + .011 * noise(rng, t, 1450, 6200)
        # Diffuse spray reflects brightly from near armour then recedes.
        spray = noise(rng, t, 3900, 9800) * drift(rng, t, .007, .30)
        spray *= .006 * (1 + shoulder * .47) * drift(rng, t, .064, .22)
        place(bus, 0, field * (wash + spray), .94 * side)
        air = .028 * noise(rng, t, 65, 328) + .017 * noise(rng, t, 176, 950)
        place(bus, 0, air * drift(rng, t, .44, .48), side * .69)
    slip = .086 * noise(rng, t, 44, 217) + .037 * noise(rng, t, 280, 1030)
    place(bus, 0, shoulder * slip, .85 * np.tanh((t - 2.8) * 3.2))

    # Sheet lightning illuminates the ground before its rolling report arrives.
    x = clock(3.3)
    previous = -10
    for at in cues["lightning"]:
        if at - previous > .5:
            delay = rng.uniform(.22, .58)
            pan = rng.uniform(-.72, .72)
            gain = rng.uniform(.147, .195)
        else:
            gain *= .36
        previous = at
        peel = noise(rng, x, 95, 578) * hit(x, .155, .011)
        roll = noise(rng, x, 29, 98) * hit(x, .94, .08) * drift(rng, x, .14, .48)
        place(bus, at + delay, gain * peel * .57, pan)
        place(bus, at + delay, gain * roll, pan * .4)
        for side in (-1, 1):
            wall = noise(rng, x, 42, 149) * hit(x, .76, .28)
            place(bus, at + delay + rng.uniform(.12, .57), gain * wall * .57, .87 * side)


def plates(bus, rng, at, gain, pan):
    """Broad short resonances of plates sliding and bedding under pressure."""
    x = clock(.215)
    rattle = noise(rng, x, 1030, 4850) * hit(x, rng.uniform(.006, .016))
    grab = noise(rng, x, 268, 983) * hit(x, rng.uniform(.018, .046), .003)
    place(bus, at, gain * (.72 * rattle + grab), pan)


def movement(bus, rng, cues):
    """Clear the foot, catch the heel, transfer weight and drag the toe."""
    x = clock(.49)
    for index, at in enumerate(cues["steps"]):
        distance = np.interp(at, [0, 1.8, 2.8, 4, 7, 13.5, 15], [.22, .57, 1.05, 1, .77, .70, .83])
        load = distance * rng.uniform(.81, 1.13)
        pan = (-1)**index * .21 * np.tanh((at - 2.8) * 2.3)
        grit = rng.uniform(.06, .98)

        # The backswing has a variable rub, never a repeated high click.
        scrub = noise(rng, x, 393, 2360) * drift(rng, x, .024, .67)
        brush = np.exp(-((x - .115) / rng.uniform(.031, .073))**2)
        place(bus, at - rng.uniform(.21, .29), distance * .045 * scrub * brush, -pan)
        if grit > .62:
            plates(bus, rng, at - rng.uniform(.089, .17), .066 * load, pan)

        # Dry slag crunches sharply. Waterlogged ground swallows the high end.
        heel = noise(rng, x, 125, 530) * .23 * hit(x, rng.uniform(.028, .063))
        # A little more edge on the heel under the heaviest swell at the title.
        presence = .083 + .118 * np.exp(-((at - 12.5) / .56)**2)
        if at >= ACTION:
            presence += .083
        heel += noise(rng, x, 829, 5190) * (presence + .18 * grit) * hit(x, .028 if at >= ACTION else .018)
        place(bus, at, load * heel, pan)
        weight = noise(rng, x, 42, 123) * hit(x, rng.uniform(.104, .16), .012)
        place(bus, at + .005, load * .32 * weight, pan * .3)
        roll = rng.uniform(.032, .086)
        # A bed of grit crushes underneath the sole as the full load arrives.
        crunch = noise(rng, x, 361, 3380) * drift(rng, x, .011, .52)
        sole = noise(rng, x, 71, 284) + (.078 + grit * .13) * crunch
        sole *= hit(x, .088, .011)
        place(bus, at + roll, load * .175 * sole, .59 * pan)
        plates(bus, rng, at + roll + rng.uniform(-.008, .041), (.064 + grit * .088) * load, pan)

        scuff = noise(rng, x, 1084, 6120) * hit(x, .058 + grit * .043, .021)
        scuff *= drift(rng, x, .009, .62)
        place(bus, at + roll, load * (.015 + .11 * grit**2) * scuff, 1.6 * pan)

    # Elbows load against one another, then the shoulder catches the weight.
    lift, stop = cues["raise"]
    for progress, spread, side in [(0, .34, -.41), (.18, .63, .28), (.58, .42, .17)]:
        x = clock((stop - lift) * spread)
        load = np.sin(np.pi * x / x[-1])**2 * drift(rng, x, .048, .43)
        slide = .085 * noise(rng, x, 149, 778) + .036 * noise(rng, x, 694, 2350)
        place(bus, lift + progress * (stop - lift), load * slide, side)
    for at, level in [(lift, .15), (lift + .081, .093), (stop - .138, .14), (stop, .24)]:
        plates(bus, rng, at, level, .24)
        x = clock(.31)
        place(bus, at, level * noise(rng, x, 78, 223) * hit(x, .08), .12)


def flyby(bus, rng, at, side):
    x = clock(.34)
    t = x - .078
    speed = rng.uniform(32, 54)
    distance = np.sqrt(1 + (speed * t)**2)
    # A bright front displaced by a darker wake. All components are broadband.
    front = .115 * noise(rng, x, 1047, 3720) * smooth(.57 - t * 26)
    wake = .146 * noise(rng, x, 197, 1380) * smooth(.66 + t * 24)
    air = (front + wake) * smooth(x / .061) / distance**1.7
    place(bus, at - .078, air, side * .96 * np.tanh(speed * t))
    crack = noise(rng, x, 1300, 8100) * hit(x, .009, .00025)
    place(bus, at, .185 * crack, side * .86)


def thunder(rng, x):
    """A low wavefront with a faster, roughened upper octave for small speakers."""
    pitch = rng.uniform(.95, 1.05)
    phase = TAU * pitch * (42 * x + 1.25 * (1 - np.exp(-x / .025)))
    body = 1.29 * np.sin(phase) * hit(x, .126, .002)
    body += .29 * noise(rng, x, 36, 83) * hit(x, .185, .015)
    upper = np.sin(phase * 3.93 + .48 * np.sin(155 * x))
    body += .81 * upper * hit(x, .081, .001)
    body += .46 * noise(rng, x, 162, 323) * hit(x, .097, .004)
    body += .55 * noise(rng, x, 315, 1720) * hit(x, .062)
    body += .76 * noise(rng, x, 1200, 7350) * hit(x, .012, .00025)
    return body


def action(bus, rng, cues):
    x = clock(2.2)
    last = -3
    for at, side in zip(cues["shots"], cues["directions"], strict=True):
        force = rng.uniform(.92, 1.09) * (1.16 if at - last > .55 else 1)
        last = at
        place(bus, at, force * thunder(rng, x), .08)
        plates(bus, rng, at + rng.uniform(.045, .078), .102, .22)
        for wall in (-1, 1):
            rebound = .122 * noise(rng, x, 235, 1180) * hit(x, .28, .032)
            rebound += .111 * noise(rng, x, 42, 121) * hit(x, .43, .087)
            place(bus, at + rng.uniform(.059, .113), force * rebound, .94 * wall)
        flyby(bus, rng, at + cues["pass"], side)


# "Ash Below". The score starts to fade at fifteen seconds while the walk continues.
ACTION = 15
HOLD = 3


def strings(t, rng, frequency):
    """A bowed section. Each partial is a cluster of slightly detuned voices."""
    size = 1 << (len(t) - 1).bit_length()
    spectrum = np.zeros(size // 2 + 1, dtype=complex)
    for n in range(1, 25):
        center = frequency * n * size / RATE
        width = (1.2 + frequency * n * .006) * size / RATE
        bins = np.arange(round(center - 4 * width), round(center + 4 * width))
        body = (1 + .61 * np.exp(-((n * frequency - 337) / 164)**2)) / (1 + (n * frequency / 925)**2)
        shape = np.exp(-.5 * ((bins - center) / width)**2)
        spectrum[bins] = body * shape * np.exp(1j * TAU * rng.random(len(bins))) / (n**1.02 * np.sqrt(width))
    tone = np.fft.irfft(spectrum)[:len(t)]
    return tone / tone.std()


def choir(x, rng, pitch):
    """Wordless basses. Narrow fundamentals and a dark, breathy vowel."""
    size = 1 << (len(x) - 1).bit_length()
    spectrum = np.zeros(size // 2 + 1, dtype=complex)
    base = 440 * 2**((pitch - 69) / 12)
    for n in range(1, 29):
        f = base * n
        presence = .16 + .57 * np.exp(-((f - 373) / 114)**2)
        presence += .38 * np.exp(-((f - 825) / 158)**2) + .11 * np.exp(-((f - 2390) / 262)**2)
        centre = f * size / RATE
        width = (.88 + .009 * f) * size / RATE
        bins = np.arange(round(centre - 4 * width), round(centre + 4 * width))
        shape = np.exp(-.5 * ((bins - centre) / width)**2)
        spectrum[bins] += presence * shape * np.exp(1j * TAU * rng.random(len(bins))) / (n**.73 * np.sqrt(width))
    voice = np.fft.irfft(spectrum)[:len(x)]
    return voice / voice.std()


def procession(bus, rng):
    """Return to the first cut's divided low strings, now anchored to a low D."""
    # The upper line sinks from E-flat to D. A second section holds the flat
    # ninth against D in the final chord instead of completing the descent.
    phrases = [
        (-.66, 2.71, (51, 38, 44), .063),
        (1.43, 2.49, (50, 38, 41), .072),
        (3.17, 1.65, (46, 39, 44), .087),
        (4.11, 1.91, (45, 38, 41), .068),
        (5.33, 2.02, (51, 38, 44), .093),
        (6.71, 2.03, (50, 38, 41), .086),
        (8.18, 1.68, (44, 38, 39), .056),
        (9.24, 1.87, (43, 38, 41), .097),
        (10.13, 1.75, (47, 38, 41), .099),
        (11.26, 1.48, (46, 38, 44), .104),
        (12.27, 6.62, (50, 51, 38, 44), .129),
    ]
    for start, duration, notes, level in phrases:
        x = clock(duration)
        bow = smooth(x / min(.22 * duration, .47)) * smooth((x[-1] - x) / min(.47 * duration, 1.39))
        bass = strings(x, rng, 36.708) + .41 * strings(x, rng, 73.416)
        place(bus, start, 1.41 * level * bow * bass)
        for side in (-1, 1):
            for position, pitch in enumerate(notes):
                f = 440 * 2**((pitch - 69 + .048 * side) / 12)
                voice = strings(x, rng, f) * drift(rng, x, .19, .13)
                gain = level * bow / (1.09 + .43 * position)
                place(bus, start + rng.uniform(-.041, .093), voice * gain, .83 * side)
            # Basses enter from the rear of the space, slightly behind the strings.
            note = notes[0] - 12 if notes[0] >= 49 else notes[0]
            singers = choir(x, rng, note + side * .06)
            breath = smooth(x / .64) * drift(rng, x, .29, .21)
            place(bus, start + rng.uniform(.033, .143), .52 * level * singers * bow * breath, .69 * side)


def brass(bus, rng):
    """Low trombone swells grind down a semitone. Leave the last two voices apart."""
    for at, duration, note, force in [
        (-.26, 2.02, 39, .061), (1.33, 2.29, 38, .073),
        (3.16, 1.47, 34, .076), (4.08, 1.62, 33, .072),
        (5.45, 1.81, 39, .094), (6.72, 2.02, 38, .089),
        (9.04, 1.58, 32, .097), (10.08, 1.86, 31, .092),
        (11.44, 1.2, 39, .098), (12.32, 6.44, 38, .118), (12.6, 6.18, 51, .061),
    ]:
        x = clock(duration)
        pressure = smooth(x / min(.58, duration * .36)) * smooth((x[-1] - x) / min(1.59, .42 * duration))
        for side in (-1, 1):
            f = 440 * 2**((note - 69 + .049 * side) / 12)
            phase = TAU * f * (x + .0041 * (1 - np.exp(-8 * x)))
            phase += .11 * np.sin(23 * x + side) + .21 * np.sin(7 * x)
            buzz = np.sin(phase) + .81 * np.sin(2 * phase) + .35 * np.sin(3 * phase)
            buzz += pressure * (.32 * np.sin(4 * phase) + .14 * np.sin(6 * phase))
            edge = strings(x, rng, f * 2) + .31 * noise(rng, x, 193, 876)
            body = .74 * np.tanh(buzz * (1 + pressure)) + .38 * edge
            place(bus, at, force * body * pressure * drift(rng, x, .26, .12), .39 * side)


def percussion(bus, rng):
    """Massed low drums, sparse double strokes, one dark metal resonance at the hold."""
    x = clock(2.91)
    for at, gain in [(1.48, .156), (3.53, .212), (5.78, .133), (6.84, .232),
                     (9.12, .144), (9.74, .102), (10.25, .234), (12.49, .274), (14.63, .164)]:
        roll = noise(rng, x, 36, 82) * hit(x, .376, .013)
        edge = noise(rng, x, 124, 598) * hit(x, .073, .005)
        skin = np.sin(TAU * (rng.uniform(43, 49) * x + 1.54 * (1 - np.exp(-x / .066))))
        place(bus, at, gain * (.76 * roll + .42 * edge + .81 * skin * hit(x, .419, .012)), rng.uniform(-.23, .23))
        for side in (-1, 1):
            wall = noise(rng, x, 47, 138) * hit(x, .62, .154)
            place(bus, at + rng.uniform(.067, .163), .34 * gain * wall, side * .91)
    x = clock(5.85)
    for side in (-1, 1):
        for f in (49, 103.82, 146.83, 155.57, 207.65):
            tone = strings(x, rng, f + side * .36)
            place(bus, 12.46, .027 * tone * hit(x, 2.34, .27), side * .82)


def music():
    score = np.zeros(((ACTION + HOLD) * RATE, 2))
    procession(score, np.random.default_rng(793))
    brass(score, np.random.default_rng(482))
    percussion(score, np.random.default_rng(813))
    echoes(score, np.random.default_rng(85), .81)
    return score * (.136 / score[:ACTION * RATE].std())


def echoes(bus, rng, decay):
    """Diffuse stereo reflections with a short pre-delay and darker late tail."""
    x = clock(decay * 5)
    length = 1 << (len(bus) + len(x) - 1).bit_length()
    mid = np.fft.rfft(bus.mean(axis=1), length)
    for channel in bus.T:
        response = noise(rng, x, 125, 3650) * hit(x, decay, .068)
        response += .45 * noise(rng, x, 100, 970) * hit(x, decay * 1.6, .11)
        response /= np.sqrt(np.sum(response**2))
        channel += .126 * np.fft.irfft(mid * np.fft.rfft(response, length))[:len(bus)]


def master(bus):
    """Linked stereo peak control with a 10 ms lookahead and gradual release."""
    peaks = np.abs(bus.reshape(-1, 240, 2)).max(axis=(1, 2))
    target = np.minimum(.981, .695 / np.maximum(peaks, .01))
    gain = np.minimum.reduce([np.roll(target, n) for n in (1, 0, -1, -2)])
    for i in range(1, len(gain)):
        gain[i] = min(gain[i], gain[i - 1] + .033)
    bus *= np.interp(np.arange(len(bus)) / 240, np.arange(len(gain)), gain)[:, None]
    t = np.arange(len(bus)) / RATE
    tail = np.exp(-.79 * np.maximum(0, t - ACTION))
    bus *= (smooth(t / .14) * tail * smooth((t[-1] - t) / .41))[:, None]
    return np.rint(bus * 32767).astype("<i2")


def render(score=None):
    raw = json.loads((ROOT.parent / "cues.json").read_text())
    cues = {key: np.asarray(value) / raw["fps"] for key, value in raw.items()}
    # Match the horizontal lens offset in the picture, calculated in frames.
    frames = np.asarray(raw["shots"])
    cues["directions"] = np.sign(.235 * np.sin(np.floor(frames * .784) * 2.1) + .035)
    bed = np.zeros((round(RATE * cues["frames"]), 2))
    if score is None:
        score = music()
    foreground = np.zeros_like(bed)
    rain(bed, np.random.default_rng(451), cues)
    movement(foreground, np.random.default_rng(191), cues)
    action(foreground, np.random.default_rng(124), cues)
    echoes(foreground, np.random.default_rng(98), .26)
    # Let the armour shifts emerge, then open a brief space for the first burst.
    t = np.arange(len(bed)) / RATE
    focus = np.interp(t, [0, 7.3, 8.29, 9.71, 10.1, 10.46, 13.5, 15],
                      [1, 1, .71, .92, .48, .82, .93, 1])
    bed *= focus[:, None]
    bus = .88 * bed + score + .91 * foreground
    # Round off the dense impact crests locally, retaining the score's dynamics elsewhere.
    for at in cues["shots"]:
        section = bus[round((at - .008) * RATE):round((at + .203) * RATE)]
        u = np.arange(len(section)) / RATE
        blend = smooth(u / .008) * smooth((u[-1] - u) / .068)
        # A lower ceiling during the first noisy crest leaves space for AAC reconstruction.
        ceiling = .583 + .130 * smooth((u - .023) / .026)
        section += blend[:, None] * (ceiling[:, None] * np.tanh(section * 1.79) - section)
    return master(bus)


def write(name, pcm):
    with wave.open(str(ROOT / name), "wb") as stream:
        stream.setparams((2, 2, RATE, len(pcm), "NONE", "uncompressed"))
        stream.writeframes(pcm.tobytes())
    print(f"{name} {len(pcm)} stereo frames, peak {np.max(np.abs(pcm))/32768:.3f}")


if __name__ == "__main__":
    orchestra = music()
    write("mix.wav", render(orchestra))
    write("music.wav", master(orchestra))
