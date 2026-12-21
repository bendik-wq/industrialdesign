# References (searched Dec 2026)

Pages were read through search summaries; the sandbox could not open them or watch the videos directly. Confidence is marked.

**Behind-the-subject type**
- Korpi, "Kinetic text behind a speaker" (korpi.ai/blog/kinetic-text-behind-speaker): a few short words, stable framing and a clear head-and-shoulders outline; have a simpler fallback. Vendor blog.
- Remotion video matting docs (remotion.dev/docs/video-matting-guide): base / text / foreground sandwich. It needs a GPU, so this skill uses Robust Video Matting on CPU.
- MatAnyone 2 (arxiv.org/html/2512.11782v2): better hair than RVM by its authors' own tests. Upgrade path if a GPU is available.

**High-end business YouTube**
- Iman Gadzhi breakdowns (youtube.com/watch?v=KPpxuDMDemY; ytscribe.com/v/cXie4DHP8aY; sozai.app/transcript/ai-edit-iman-gadzhi-videos): one colour per video, word-by-word blur-in type, true 3D layers and extrusion, motion blur. Third-party.
- Johnny Harris breakdowns (makemoonshot.co/blog/johnny-harris-style-editing; blog.editorduel.com): camera-tracked maps with labels parented in 3D; faster cutting in the hook than in the body. Third-party.
- Fly-throughs (mariosomedia.com/blog/aftereffectsflythrough): z-axis camera move, defocus on far layers, eased ends.

**Retention**
- Retention Rabbit 2025, quoted by several blogs: about 55% of viewers leave in the first minute; videos above 65% retention at one minute have much longer view time. Correlation, second-hand.
- First-30-seconds guides (prepublish.ai/guides/first-30-seconds; 1of10.com): pay off the title early, no channel intro before the hook. Exact percentages conflict between sources, so no targets are copied here.

**Motion and sound**
- Motion principles for Remotion (remocn.dev/docs/craft/motion-principles): 3-6 frame stagger, one focal element moving at a time.
- Pixflow on whooshes (pixflow.net/blog/cinematic-whoosh-sound-effects): the whoosh leads, the impact lands; its length matches the move.

**Launch films, studied frame by frame** (downloaded from X, 24-frame sheets plus scene-cut counts)
- evy.io film (x.com/motionstashco/status/2120983506230681641, 48 s, 9 hard cuts): black field lit by one glowing gradient band, interface as dark glass, tight sentence-case type, everything else empty. The best-looking of the set.
- Cinetic (x.com/LexnLin/status/2106891315371737480, 30 s, 2 hard cuts): one object, a text caret, carries the viewer through every scene; holds keep creeping instead of freezing.
- Motion (x.com/_adishj/status/2062203755718930550, 80 s, 29 hard cuts, 936K views): story first (a joke about being late), black breathing frames between sections.
- StudyTipt highlight reel (x.com/vfxdinal/status/1778579789361623203, 41 s, 15 hard cuts): talking-head edit; repeated type with an object passing in front, one lime accent throughout.

Takeaways used here: one light, few cuts, calm type, constant slow drift, one accent. View counts say nothing about which of these caused the views.

**Drawing over footage**
- VideoDoodles, SIGGRAPH 2023 (em-yu.github.io/research/videodoodles): hand-drawn animation sits right when each drawing is a flat canvas placed in the scene's real depth, with correct occlusion. That is how `S.ink()` works.
- Third-party skill packs (Cinetic, video-motion-craft, cinematic-skills and others on GitHub) were found but not installed.

**Transitions and drawn effects (v2)**
- School of Motion on match cuts (schoolofmotion.com/tutorials/match-cuts): carry the movement across the cut (leave on frame 6, arrive on frame 7), match shapes, and keep one constant thing to watch. The thread is that constant.
- Spider-Verse look (cartoonbrew.com/feature-film/if-its-not-broke-break-it-sony-imageworks-renegade-approach-to-spider-man-into-the-spider-verse-167321.html; WIRED interview): characters mostly on twos, camera often on ones, graphic lines in place of blur. Used here for ink against camera.
- The two-frame limit on impact frames is our own working rule; no source found states it.
