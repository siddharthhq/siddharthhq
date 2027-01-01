<p align="center"><img src="board/top.svg" width="100%" align="top" alt="Siddharth. I build tools that show their work."><a href="https://github.com/siddharthhq/secagent"><img src="board/secagent.svg" width="50%" align="top" alt="secagent: attacks your app in a sandbox, proves the bug, writes a fix, then replays the attack"></a><a href="https://siddharthhq.github.io/boardlens/"><img src="board/boardlens.svg" width="50%" align="top" alt="BoardLens: point at any part of a circuit board to see what it is and why it's there"></a><a href="https://github.com/siddharthhq/room-playground"><img src="board/room.svg" width="50%" align="top" alt="Room Playground: design a real-size 3D room by talking to an AI"></a><a href="https://blast-radius-zeta.vercel.app"><img src="board/blast.svg" width="50%" align="top" alt="Blast Radius: scores AI agent actions by how hard they are to undo"></a><a href="https://github.com/siddharthhq/drishti-SAR"><img src="board/drishti.svg" width="50%" align="top" alt="DrishtiSAR: spots new construction in radar images"></a><a href="https://github.com/siddharthhq/climate-risk-india-drought"><img src="board/climate.svg" width="50%" align="top" alt="Climate Risk India: 0 to 100 risk scores for 32 cities"></a><img src="board/edge.svg" width="100%" align="top" alt=""></p>

Every chip on the board is a link. Two of them open live, with nothing to install:

- **[BoardLens](https://siddharthhq.github.io/boardlens/)**: point at a part on a real circuit board and find out what it does. ([code](https://github.com/siddharthhq/boardlens))
- **[Blast Radius](https://blast-radius-zeta.vercel.app)**: replay three AI agent incidents and see which actions needed a human. ([code](https://github.com/siddharthhq/blast-radius))

### If you only look at one, make it secagent

[secagent](https://github.com/siddharthhq/secagent) doesn't guess that your code might be vulnerable. It breaks in, inside a sandbox, and shows you how:

```
FOUND SQL injection: POST /api/search (q) app.py:16
FOUND command injection: GET /ping (host) app.py:56
FOUND insecure direct object reference (IDOR): GET /note (id) app.py:76
```

Then it writes a small patch and runs the same attack again. The patch only counts if the attack now fails and the app still works. It found 22 of 23 known bugs with no false alarms on [its own benchmark](https://github.com/siddharthhq/secagent#accuracy), which is small and mostly made of my own test apps.

### Also on the bench

- **[NegotiAI](https://github.com/siddharthhq/negoti_ai)** turns a rent renewal, medical bill or salary offer into a counter-offer you can send.
- **[ReflectAI](https://github.com/siddharthhq/reflectai-journal-reflection-memory)** is a journal that remembers past entries and points out patterns.
- **[MediFlow](https://github.com/siddharthhq/mediflow)** reads prescriptions and flags drug interactions.
- **[Fake job detector](https://github.com/siddharthhq/fake-job-posting-detector)** compares classic ML models at spotting scam job posts.
- **[Gesture Detection](https://github.com/siddharthhq/Gesture-Detection-)** controls Mac volume and Spotify with hand gestures.
