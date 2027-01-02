---
name: garageband
description: Make any kind of original music in GarageBand - rock, folk, hip-hop, R&B, funk, jazz, pop, game or film music, a jingle, a full symphony. Writes it in code, opens it as a real colour-coded GarageBand project, mixes and masters an MP3, checks the sound, and can film it playing. Use for /garageband, /symphony, "write a song", "make a beat", "make me some drums", "a song like <artist>", "compose music", "make a symphony", "make it in GarageBand", "score for the video", "game music", "theme tune", or "fix the mix".
---

# /garageband

Tools live in the `studio` repo, folder `studio/` (the working copy with all the recordings is `labs/symphony`). Pick the path, then follow the rules at the end. Songs go on studio.jaybulb.com; films with a score are in its `films/` folder.

| Want | Use |
|---|---|
| A song with a band, any style | `band.py`, `songs/<name>.py`, `song.py` |
| Drums or a beat | `drums.py` (sounds from scratch), `drums2.py` (phrases, 808, beat switch) |
| Orchestra, film score, symphony | `engine.py`, `compose.py` |
| Make it sound like people, not a computer | `real.py` (see The second half) |
| Many songs in a row | `./batch.sh name real:name` (`real:` redoes the mix only) |
| Fix a dull or tinny mix | `tinny.py` to measure, `tone.py` and `smooth.py` to fix |

## Any song

1. **Research the style first.** One subagent for each artist or genre, one at a time: tempo, chords, drums, form, how the writing works. Inspired by, never copied: new tune, new words, and never a clone of a real artist's voice.
2. **Write** `songs/<name>.py`: tracks, then `s.sec(name, chords, drums=, bass=, strum=, pick=, comp=, hold=, lead=, words=)`. Copy the shape of `songs/mayer.py` (band), `songs/kendrick.py` (rap with a beat switch) or `songs/miles.py` (no words).
3. **Check** `python3 song.py --check <name>` and `python3 words.py <name>`: range, tune against chords, syllables against notes.
4. **Build** `python3 song.py <name>`: plays each track alone to measure it, sets the faders, saves the coloured project, exports, masters and marks it. About four minutes, and GarageBand has the screen, so no typing. Output goes to `~/Music/Songs`.
5. **Second half** `python3 real.py <name>`: the same song on recorded instruments. Then `tinny.py` must say ok and `repeat.py` must stay under 20%.
6. **Send it and wait.** He judges by ear; Claude cannot hear. Send the MP3 in the chat, never open it in Music.

A pass is not an A. `qa.py` once gave 12 out of 12 to a song he graded C+, because nothing measured bass or tone. When he hears a fault the marks missed, add a mark for it.

## Sound

- Bass must be heard on a phone: keep energy at 80 to 250 Hz and add overtones. GarageBand's synth basses (programs 38, 39) sound an octave low, and `band.py` corrects that
- Too much at 2 to 4 kHz is what "tinny" and "ringtone" mean
- Play rhythm guitars twice, left and right (`thicken`)
- No loops, and no bar that only repeats: phrases that ask and answer, silences, a switch
- A tune played by an instrument the whole way sounds like a ringtone. Give it a voice, or give it rests
- Test each track where it plays most, or a resting track reads as silent
- Voice is off by default (`--voice`). Use only a voice he has agreed to, and check whose voice came back
- No accordion or harmonica (it loads church organs). Good ones: saxophone, brass, choir, vibraphone, clavinet, electric piano. Drum programs: 0 SoCal, 8 Retro Rock, 16 Epic Electro, 25 Boutique 808, 32 Roots

## The second half: why it stops sounding computer generated

GarageBand opened from MIDI plays its small starter sounds. The same Mac holds recorded ones, and `real.py` uses those.

| Part | What it does |
|---|---|
| `real.py` | Recorded guitar, bass, strings, choir and brass, offline. Piano, organ and some drum kits only load in GarageBand, so it exports those alone |
| `kits.py` | Drum kits hit by hit from recordings, a different take each time |
| `human.py` | Timing and force measured from real drummers (Google's Groove MIDI set, CC BY 4.0). The whole band drifts together, about 7 ms |
| `chop.py` | Cuts samples from one of our own songs. Never from a real record |
| `ride.py`, `duck.py`, `room.py` | Verses quieter than choruses, backing dips under the tune, one shared room |
| `smooth.py` | Takes out whistles. Electric guitar speakers 4 and 12 ring at 3 kHz |
| `tinny.py`, `samey.py`, `repeat.py` | Tone against real records, how much sections change, repeated bars |
| `collect.py` | One folder per artist in `~/Documents/Josh/Songs` |

- `./batch.sh <name>` builds a finished song with no GarageBand on screen; only `band:<name>` opens it. Each song leaves about 2 GB in `build/real`, so delete that song's folder once it is published
- "did not load" on one instrument is usually a one-off: run that song again
- One build at a time: `gb.sh` clicks GarageBand's own menus. Never start a second one, and never edit a script that is running
- `band.py`'s drum letters are fixed (`T` is tambourine); an unknown letter stops the song
- A bass stops at low E. Check notes `song.py` calls out of range
- Singing: robot voices (say, vocoders) all failed by ear. Music only until there is a real singing voice he picked

## Words

One plain object, never name the feeling. "Two Cups Out" (two coffee cups after a breakup) nearly made him cry. Let the last verse move the object, not explain it.

## Orchestra

"Can You?" (Symphony No. 1 in D minor) in `compose.py` is the worked example: copy its shape, never its tunes.

| File | Does |
|---|---|
| `learn.py` | Counts chord moves, cadences, leaps and phrases in 559 movements. Writes `style.json`. Statistics, not a neural net |
| `engine.py` | The band, Roman-numeral chords, voice leading, MIDI |
| `compose.py` | The score: `m.sec(chords, tune, lead, pads, bass, dyn=...)`, then `m.line()` for counter-tunes |
| `grade.py` | Eleven marks. Prints each fault with its bar |
| `soundcheck.py` | Plays every note of every sound, to catch silent ones |
| `make.sh` | Score to MIDI to mastered MP3 in `~/Music/Symphony` |
| `garageband.sh` | Loads the MIDI, saves the project, plays it, films the screen |
| `colour.py` | One colour per family: GarageBand opens every track green, so always run this, then save |
| `film.sh` | Films the playing project and lays the MP3 under it |

### Order

1. **Idea.** One sentence, and one small musical shape that carries it. Decide where the shape may appear and where it must not.
2. **Corpus.** `~/.cache/symphony-corpus` holds only the `harmonies notes measures` folders of the DCMLab repos on GitHub (sparse clone). It is CC BY-NC-SA: never commit it. `style.json` is enough to write from; `grade.py` also needs `tunes.pickle` from `learn.py`.
3. **Write.** Tunes by hand, chords as Roman numerals. The corpus advises, it does not compose.
4. **Send a draft early.** `./make.sh`, then send the MP3. He judges by ear and Claude cannot hear.
5. **Grade.** `python3 grade.py 40`, fix, repeat until every mark passes. Do not lower a mark to pass it; measure what the masters do instead.
6. **One outside reader.** One subagent reads the score and names the weakest eight things. Passing the marks is not the same as being good: this found the real faults last time.
7. **GarageBand.** `./garageband.sh score.mid "Name"`, then `python3 colour.py`, Cmd-S, `./film.sh film.mp4 song.mp3 40`. Close any open project first, and never save over his.
8. **Look.** Waveform and spectrum with ffmpeg: waves that build, the tallest near the end, no silent holes.

## Craft

- One peak a movement, late. Hold an instrument back for it
- Air before a new tune. Break a tune into smaller pieces to build tension
- Change the scoring on every return. Every player rests; everyone at once is an event
- Double at the octave more than the unison. One tune in front; the counter-tune moves when it holds
- Drums and cymbals mark arrivals only. Bend the tempo at joins, swell the long notes
- Songs: sections of 8 to 24 bars, a lift before the chorus, a contrast in the bridge

## GarageBand facts (10.4.11)

- `open -a GarageBand file.mid` imports names, tempo, notes and swells. Volume (CC7) and pan (CC10) move the faders once it starts playing, so set the balance there
- First load takes about a minute on the iMac. No scripting dictionary to speak of: System Events presses the menus
- No timpani, no pizzicato. `write_midi(garageband=True)` uses the bass drum and harp; the MP3 uses Apple's system bank for both
- One time signature a project: 3/4 movements sound right but the bar lines read 4/4
- Its recorded orchestra is in `/Library/Application Support/Logic/Sampler Instruments/09 Orchestral`, and `render.swift` plays it without opening the app
- Others' MCP: yuta-ron/garageband-mcp (MIT). A script has been enough so far
