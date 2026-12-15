// Headless host for OpenUtau.Core: build a project from the NPCF vocal JSON,
// save it as .ustx, phonemize it, and render a mixdown WAV without the GUI.
using System;
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;
using OpenUtau.Core;
using OpenUtau.Core.Format;
using OpenUtau.Core.Ustx;
using OpenUtau.Classic;
using Serilog;

class Program {
    static readonly System.Collections.Concurrent.BlockingCollection<Action> uiQueue = new();

    static void Pump(Func<bool> done, int timeoutSeconds) {
        var deadline = DateTime.UtcNow.AddSeconds(timeoutSeconds);
        while (!done() && DateTime.UtcNow < deadline) {
            if (uiQueue.TryTake(out var action, 50)) action();
        }
        while (uiQueue.TryTake(out var rest, 0)) rest();
    }

    static int Main(string[] args) {
        string voxJson = args[0], ustxPath = args[1], wavPath = args[2];
        string singerId = args.Length > 3 ? args[3] : "Chiaki";
        int transpose = args.Length > 4 ? int.Parse(args[4]) : 0;   // semitones
        Log.Logger = new LoggerConfiguration().MinimumLevel.Information().WriteTo.Console().CreateLogger();

        System.Text.Encoding.RegisterProvider(System.Text.CodePagesEncodingProvider.Instance);
        ToolsManager.Inst.Initialize();
        DocManager.Inst.Initialize(Thread.CurrentThread, TaskScheduler.Default);
        // Stand-in for the GUI's dispatcher: work posted to the "UI thread" is queued
        // and run by Pump() on this (main) thread.
        DocManager.Inst.PostOnUIThread = action => uiQueue.Add(action);
        SingerManager.Inst.Initialize();
        // No sound card needed; the GUI normally installs a real output here.
        PlaybackManager.Inst.AudioOutput = new OpenUtau.Audio.DummyAudioOutput();
        Console.WriteLine("singers: " + string.Join(", ", SingerManager.Inst.Singers.Keys));

        using var doc = JsonDocument.Parse(File.ReadAllText(voxJson));
        double bpm = doc.RootElement.GetProperty("bpm").GetDouble();
        var project = Ustx.Create();
        project.tempos = new System.Collections.Generic.List<UTempo> { new UTempo(0, bpm) };
        project.tracks.Clear();
        var track = new UTrack(project) { TrackNo = 0, TrackName = "Vox" };
        track.Singer = SingerManager.Inst.GetSinger(singerId);
        track.Phonemizer = OpenUtau.Api.PhonemizerFactory.Get(typeof(OpenUtau.Core.DiffSinger.DiffSingerEnglishPhonemizer)).Create();
        project.tracks.Add(track);
        var part = new UVoicePart { trackNo = 0, position = 0, name = "NPCF jingle" };
        int end = 0;
        foreach (var n in doc.RootElement.GetProperty("notes").EnumerateArray()) {
            int pos = (int)Math.Round(n.GetProperty("beat").GetDouble() * 480);
            int dur = (int)Math.Round(n.GetProperty("beats").GetDouble() * 480);
            var note = project.CreateNote(n.GetProperty("midi").GetInt32() + transpose, pos, dur);
            string word = new string(n.GetProperty("word").GetString().Where(c => char.IsLetter(c) || c == '\'').ToArray()).ToLowerInvariant();
            note.lyric = n.GetProperty("si").GetInt32() == 0 ? word : "+";
            part.notes.Add(note);
            end = Math.Max(end, pos + dur);
        }
        part.Duration = end + 480 * 4;
        project.parts.Add(part);
        Ustx.Save(ustxPath, project);

        project = Ustx.Load(ustxPath);
        DocManager.Inst.ExecuteCmd(new LoadProjectNotification(project));
        project = DocManager.Inst.Project;
        Console.WriteLine($"singer found: {project.tracks[0].Singer?.Found} ({project.tracks[0].Singer?.Name}); phonemizer: {project.tracks[0].Phonemizer?.GetType().Name}; renderer: {project.tracks[0].RendererSettings.renderer}");
        project.ValidateFull();
        var vp = (UVoicePart)project.parts[0];
        Pump(() => vp.PhonemesUpToDate && vp.phonemes.Count > 0, 120);
        Console.WriteLine($"phonemes: {vp.phonemes.Count} upToDate={vp.PhonemesUpToDate}: " + string.Join(" ", vp.phonemes.Take(40).Select(p => p.phoneme)));
        var render = PlaybackManager.Inst.RenderMixdown(project, wavPath);
        Pump(() => render.IsCompleted, 1800);
        Console.WriteLine(File.Exists(wavPath) ? $"rendered {wavPath} ({new FileInfo(wavPath).Length} bytes)" : "NO WAV WRITTEN");
        return File.Exists(wavPath) ? 0 : 1;
    }
}
