s.boot;

(
// VOZ 1 — Grave, reverb corto, LPF 800Hz
SynthDef(\xnerv_voz1, {
    arg freq = 100, amp = 0.4, wave = 0, duracion = 3;
    var sig, env;
    env = EnvGen.kr(Env.linen(0.5, duracion, 1.0), doneAction: 2);
    sig = Select.ar(wave, [
        SinOsc.ar(freq),
        Pulse.ar(freq),
        Saw.ar(freq),
        WhiteNoise.ar()
    ]);
    sig = LPF.ar(sig, 800);
    sig = FreeVerb.ar(sig, mix: 0.4, room: 0.3);
    sig = sig * amp * env;
    Out.ar(0, sig ! 2);
}).add;

// VOZ 2 — Media, reverb medio, delay sutil
SynthDef(\xnerv_voz2, {
    arg freq = 500, amp = 0.2, wave = 0, duracion = 3;
    var sig, env;
    env = EnvGen.kr(Env.linen(0.5, duracion, 1.0), doneAction: 2);
    sig = Select.ar(wave, [
        SinOsc.ar(freq),
        Pulse.ar(freq),
        Saw.ar(freq),
        WhiteNoise.ar()
    ]);
    sig = FreeVerb.ar(sig, mix: 0.9, room: 0.9);
    sig = sig + CombL.ar(sig, 0.5, 0.3, 2.0) * 0.3;
    sig = sig * amp * env;
    Out.ar(0, sig ! 2);
}).add;

// VOZ 3 — Aguda, reverb largo, HPF 1000Hz, LPF 3000Hz
SynthDef(\xnerv_voz3, {
    arg freq = 3000, amp = 0.08, wave = 0, duracion = 3;
    var sig, env;
    env = EnvGen.kr(Env.linen(0.5, duracion, 1.0), doneAction: 2);
    sig = Select.ar(wave, [
        SinOsc.ar(freq),
        Pulse.ar(freq),
        Saw.ar(freq),
        WhiteNoise.ar()
    ]);
    sig = HPF.ar(sig, 1000);
    sig = LPF.ar(sig, 3000);
    sig = FreeVerb.ar(sig, mix: 1.0, room: 1.0);
    sig = sig * amp * env;
    Out.ar(0, sig ! 2);
}).add;

// COMPRESOR GENERAL
SynthDef(\xnerv_compresor, {
    var sig;
    sig = In.ar(0, 2);
    sig = Compander.ar(sig, sig,
        thresh: 0.3,
        slopeBelow: 1.0,
        slopeAbove: 0.3,
        clampTime: 0.01,
        relaxTime: 0.1
    );
    ReplaceOut.ar(0, sig);
}).add;
)

(
OSCdef(\xnerv_launch, { |msg|
    var waveform_map, silencio_map, p1, p2, p3;
    waveform_map = Dictionary["sine" -> 0, "square" -> 1, "saw" -> 2, "noise" -> 3];
    silencio_map = Dictionary["corto" -> 2, "moderado" -> 4, "largo" -> 7];
    ~perfil = File.readAllString(
        "C:/Users/Nico/PycharmProjects/Xnerv/xnerv_perfil.json"
    ).parseJSON;
    p1 = ~perfil["resultado"]["voz_1"];
    p2 = ~perfil["resultado"]["voz_2"];
    p3 = ~perfil["resultado"]["voz_3"];

    ~voz1 = Routine({
        loop({
            Synth(\xnerv_voz1, [
                \freq, rrand(p1["hz_min"].asFloat, p1["hz_max"].asFloat),
                \amp, 0.4,
                \wave, waveform_map[p1["waveform"]],
                \duracion, 3
            ]);
            silencio_map[p1["silencio"]].wait;
        });
    });

    ~voz2 = Routine({
        loop({
            Synth(\xnerv_voz2, [
                \freq, rrand(p2["hz_min"].asFloat, p2["hz_max"].asFloat),
                \amp, 0.2,
                \wave, waveform_map[p2["waveform"]],
                \duracion, 3
            ]);
            silencio_map[p2["silencio"]].wait;
        });
    });

    ~voz3 = Routine({
        loop({
            Synth(\xnerv_voz3, [
                \freq, rrand(p3["hz_min"].asFloat, p3["hz_max"].asFloat),
                \amp, 0.08,
                \wave, waveform_map[p3["waveform"]],
                \duracion, 3
            ]);
            silencio_map[p3["silencio"]].wait;
        });
    });

    ~voz1.play;
    ~voz2.play(TempoClock.default, 1.5);
    ~voz3.play(TempoClock.default, 3.0);
	~comp = Synth.tail(s, \xnerv_compresor);

}, '/xnerv/launch');
)