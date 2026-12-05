// Open City's launcher for Windows as a program: OpenCityLauncher.exe.
//
// It does nothing of its own but start the launcher's script, launcher/OpenCity.bat,
// which fetches the game and Godot, keeps the game up to date and starts it. So there is
// one launcher, not two: this is the same thing with a program's face.
//
// Each start it asks the game's repository for the newest launcher script and uses that,
// so a change to the script reaches everyone without a new program being handed out.
// With no network it uses the script it had last time, and the very first time, with no
// network, the copy of the script that was put inside it when it was built.
//
// Put it in a folder of its own. It makes "OpenCityFiles" beside itself, as the script
// does, and keeps the script there too (OpenCityFiles\launcher-script.txt, plain text).
//
// Built by tools/build_launcher.ps1 with the C# compiler every Windows already has, so
// it is written in the older C# that compiler knows.
using System;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Reflection;
using System.Text;

static class OpenCityLauncher
{
    const string NewestScript = "https://raw.githubusercontent.com/namelesswalaby/open-city/main/launcher/OpenCity.bat";

    static int Main()
    {
        int code;
        try { code = Run(); }
        catch (Exception e)
        {
            Console.WriteLine();
            Console.WriteLine("Open City's launcher stopped: " + e.Message);
            code = 1;
        }
        if (code != 0 && Environment.GetEnvironmentVariable("OC_NO_PAUSE") == null)
        {
            Console.WriteLine();
            Console.WriteLine("Press Enter to close.");
            Console.ReadLine();
        }
        return code;
    }

    static int Run()
    {
        try { Console.Title = "Open City"; } catch { }
        string home = AppDomain.CurrentDomain.BaseDirectory;       // (ends with a backslash, as the script expects)
        string files = Path.Combine(home, "OpenCityFiles");
        Directory.CreateDirectory(files);
        string script = Path.Combine(files, "launcher-script.txt");

        byte[] text = Fetch();
        if (text == null && File.Exists(script)) text = File.ReadAllBytes(script);
        if (text == null || !LooksRight(text)) text = Inside();
        File.WriteAllBytes(script, text);

        // The script is read and run by Windows' own PowerShell, the way the .bat does it.
        ProcessStartInfo how = new ProcessStartInfo("powershell.exe",
            "-NoProfile -Command \"Invoke-Expression (Get-Content -Raw -LiteralPath $env:OC_SELF)\"");
        how.UseShellExecute = false;
        how.EnvironmentVariables["OC_SELF"] = script;
        how.EnvironmentVariables["OC_HOME"] = home;
        using (Process p = Process.Start(how))
        {
            p.WaitForExit();
            return p.ExitCode;
        }
    }

    // The newest script from the repository, or null if it cannot be had or is not one.
    static byte[] Fetch()
    {
        string from = Environment.GetEnvironmentVariable("OC_LAUNCHER_SCRIPT");     // (a test may point this somewhere else)
        if (string.IsNullOrEmpty(from)) from = NewestScript;
        try
        {
            ServicePointManager.SecurityProtocol |= (SecurityProtocolType)3072;     // TLS 1.2
            HttpWebRequest ask = (HttpWebRequest)WebRequest.Create(from);
            ask.UserAgent = "OpenCityLauncher";
            ask.Timeout = 15000;
            using (WebResponse answer = ask.GetResponse())
            using (Stream s = answer.GetResponseStream())
            using (MemoryStream all = new MemoryStream())
            {
                s.CopyTo(all);
                byte[] got = all.ToArray();
                return LooksRight(got) ? got : null;
            }
        }
        catch { return null; }
    }

    static bool LooksRight(byte[] text)
    {
        if (text.Length < 2000 || text.Length > 1000000) return false;
        string t = Encoding.UTF8.GetString(text);
        return t.StartsWith("<# :") && t.Contains("OpenCityFiles");
    }

    static byte[] Inside()
    {
        using (Stream s = Assembly.GetExecutingAssembly().GetManifestResourceStream("OpenCity.bat"))
        using (MemoryStream all = new MemoryStream())
        {
            s.CopyTo(all);
            return all.ToArray();
        }
    }
}
