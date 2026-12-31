# KJV Bible voices

Reads the whole King James Bible aloud, with a voice for each person, for the free [KJV Holy Bible app](https://thekingdomstewards.org/apps/) of The Kingdom Stewards.

- The words are the King James Version, unchanged.
- Voices: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0), run with [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) (MIT). They are computer voices, not recordings of people.
- Who speaks each part: MACULA Quotation and Speaker Data, © 2023 Clear Bible, Inc., CC BY 4.0, moved to the verse numbers of the KJV, with corrections of our own in `tool/voice/fixes.txt`.
- `tool/story/`: the same voices for the talking children's stories. The stories are not kept here; they are © 2026 The Kingdom Stewards.
- `listen/listen-1.zip`: Vosk's small US English model by [Alpha Cephei](https://alphacephei.com/vosk/models) (Apache 2.0), unchanged, so the app can understand “Bible, pause” on the phone itself.
- `helper/`: six voices for the app's Bible helper, made on the phone itself. Kokoro-82M with its numbers kept in 8 bits and the lengths of the sounds given as well, and lists of how each word is said. `cat helper/helper-1.zip.* > helper-1.zip`.
- The melodies and the soft sounds are made by the scripts here.

The recordings may be shared freely. Please keep this page's credits with them.
