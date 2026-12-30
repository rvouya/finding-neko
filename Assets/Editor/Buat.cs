using UnityEditor; using UnityEditor.Build.Reporting; using UnityEngine;
/// Membuat game Windows. Menu: Neko > Buat exe
public static class Buat {
    [MenuItem("Neko/Buat exe")] public static bool Exe() {
        PlayerSettings.productName = "Finding Neko"; PlayerSettings.companyName = "Kelompok Neko"; PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow; QualitySettings.vSyncCount = 1;
        var r = BuildPipeline.BuildPlayer(new[] { "Assets/Adegan/Main.unity" }, "Build/FindingNeko/FindingNeko.exe", BuildTarget.StandaloneWindows64, BuildOptions.None).summary;
        // Lisensi model kucing mewajibkan atribusi ikut dibagikan bersama game
        System.IO.File.WriteAllText("Build/FindingNeko/KREDIT.txt", "Model kucing: \"Munchkin Cat\" oleh Nyilonelycompany (Sketchfab), lisensi CC BY-NC-SA 4.0\r\nhttps://creativecommons.org/licenses/by-nc-sa/4.0/\r\nDiubah: dirangka dan dianimasikan ulang.\r\n\r\nGerakan tokoh: Mixamo.\r\n\r\nReferensi pohon prosedural: \"Procedural Tree - Blender Geometry Nodes\" oleh Olivier Pinon (YouTube)\r\nhttps://www.youtube.com/watch?v=--KlVoWsoPk\r\n\r\nReferensi bangunan prosedural: \"Blender: Procedural building with geometry nodes\" oleh Kammerbild (YouTube)\r\nhttps://www.youtube.com/watch?v=RvMMALNTt2Y\r\n");
        Debug.Log($"UKUR build {r.result} {r.totalSize / 1048576} MB galat {r.totalErrors}"); return r.result == BuildResult.Succeeded;
    }
    public static void Otomatis() => EditorApplication.Exit(Exe() ? 0 : 4);
}
