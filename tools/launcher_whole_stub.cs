// A stand-in for Godot's console program, for tools/launcher_whole.ps1 only. It is never shipped.
//
// The launcher gets the game ready by running "Godot_v<version>_win64_console.exe --headless
// --path <game> --import". The test puts this program there under that name. It runs the real
// Godot beside it (the same name without "_console") with the same arguments, waits for it,
// and then takes away some of the ".import" files Godot made, as the test's plan says: that is
// what an import that stopped early leaves behind (on 2026-12-28: 255 models with none).
//
// The plan is the file named by OC_TEST_PLAN, one line each:   <go>|<path under the game>
// where <go> is a number (only on that go, counted from 1 in the file "<plan>.go") or * (every go).
using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Text;

static class Stub
{
    static int Main(string[] args)
    {
        string here = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);
        string me = Path.GetFileName(Assembly.GetExecutingAssembly().Location);
        string real = Path.Combine(here, me.Replace("_console", ""));
        StringBuilder line = new StringBuilder();
        string game = null;
        for (int i = 0; i < args.Length; i++)
        {
            if (args[i] == "--path" && i + 1 < args.Length) game = args[i + 1];
            if (line.Length > 0) line.Append(' ');
            line.Append(args[i].IndexOf(' ') >= 0 ? "\"" + args[i] + "\"" : args[i]);
        }
        ProcessStartInfo how = new ProcessStartInfo(real, line.ToString());
        how.UseShellExecute = false;
        int code;
        using (Process p = Process.Start(how)) { p.WaitForExit(); code = p.ExitCode; }

        string plan = Environment.GetEnvironmentVariable("OC_TEST_PLAN");
        if (string.IsNullOrEmpty(plan) || !File.Exists(plan) || game == null) return code;
        string counter = plan + ".go";
        int go = 1;
        if (File.Exists(counter)) { int.TryParse(File.ReadAllText(counter).Trim(), out go); go++; }
        File.WriteAllText(counter, go.ToString());
        foreach (string raw in File.ReadAllLines(plan))
        {
            string[] parts = raw.Split(new char[] { '|' }, 2);
            if (parts.Length != 2) continue;
            if (parts[0] != "*" && parts[0] != go.ToString()) continue;
            string at = Path.Combine(game, parts[1].Replace('/', Path.DirectorySeparatorChar));
            if (File.Exists(at)) File.Delete(at);
        }
        return code;
    }
}
