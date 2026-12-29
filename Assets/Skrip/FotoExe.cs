using System; using System.Collections; using System.IO; using System.Linq; using UnityEngine; using UnityEngine.AI; using UnityEngine.InputSystem; using UnityEngine.Rendering; using UnityEngine.Rendering.Universal;
/// Uji exe tanpa jendela: FindingNeko.exe -batchmode -foto Logs/x.jpg [-tanpabatch]. Tidak aktif saat bermain biasa.
public class FotoExe : MonoBehaviour {
    [RuntimeInitializeOnLoadMethod] static void Mulai() { if (Environment.GetCommandLineArgs().Contains("-foto")) new GameObject("FotoExe").AddComponent<FotoExe>(); }
    IEnumerator Start() {
        var a = Environment.GetCommandLineArgs(); var u = (UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline;
        if (a.Contains("-tanpabatch")) u.useSRPBatcher = GraphicsSettings.useScriptableRenderPipelineBatching = false;
        yield return new WaitForSeconds(2); var c = Camera.main;
        if (a.Contains("-dari")) { var v = a[Array.IndexOf(a, "-dari") + 1].Split(',').Select(x => float.Parse(x, System.Globalization.CultureInfo.InvariantCulture)).ToArray(); Permainan.I.pemain.enabled = false; Permainan.I.panelMenu.SetActive(false); c.transform.SetPositionAndRotation(new Vector3(v[0], v[1], v[2]), Quaternion.Euler(0, v[3], 0)); } var rt = new RenderTexture(1600, 900, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); c.targetTexture = rt; c.Render(); c.Render();
        if (a.Contains("-ukur")) {   // waktu gambar per frame (CPU + GPU, 1080p) dari beberapa titik jalan
            QualitySettings.vSyncCount = 0; var hd = new RenderTexture(1920, 1080, 24, RenderTextureFormat.ARGB32); c.targetTexture = hd; var titik = new Texture2D(1, 1, TextureFormat.RGB24, false); Permainan.I.pemain.enabled = false;
            foreach (var px in new[] { -20f, 0, 20 }) foreach (var ar in new[] { 0f, 90, 180, 270 }) {
                c.transform.SetPositionAndRotation(new Vector3(px, 1.5f, 0), Quaternion.Euler(5, ar, 0)); var w = new System.Collections.Generic.List<double>();
                for (var i = 0; i < 70; i++) { var s = System.Diagnostics.Stopwatch.StartNew(); c.Render(); RenderTexture.active = hd; titik.ReadPixels(new Rect(0, 0, 1, 1), 0, 0); if (i >= 10) w.Add(s.Elapsed.TotalMilliseconds); yield return null; }
                w.Sort(); Debug.Log($"UKUR gambar x {px} arah {ar}: tengah {w[30]:0.0} ms, terburuk-5% {w[57]:0.0} ms");
            }
            c.targetTexture = rt; c.Render();
        }
        RenderTexture.active = rt; var x = new Texture2D(1600, 900, TextureFormat.RGB24, false); x.ReadPixels(new Rect(0, 0, 1600, 900), 0, 0); File.WriteAllBytes(a[Array.IndexOf(a, "-foto") + 1], x.EncodeToJPG(90));
        foreach (var r in FindObjectsByType<MeshRenderer>(FindObjectsInactive.Exclude)) { var s = r.sharedMaterials; if (!s.Any(m => m && m.name.StartsWith("jalan_"))) continue; var q = r.GetComponent<MeshFilter>().sharedMesh; Debug.Log($"UKUR {r.name} lm {r.lightmapIndex} blok {r.HasPropertyBlock()} probe {r.lightProbeUsage} sub {q.subMeshCount} atribut {string.Join(",", q.GetVertexAttributes().Select(v => v.attribute + ":" + v.format + v.dimension))}"); foreach (var m in s) Debug.Log($"UKUR   {m.name} {m.shader.name} {m.GetColor("_BaseColor")} tex {m.GetTexture("_BaseMap")} emis {m.GetColor("_EmissionColor")} kunci {string.Join(" ", m.shaderKeywords)}"); }
        var j = new NavMeshPath(); var p = Permainan.I; NavMesh.SamplePosition(p.pemain.transform.position, out var h, 2, -1); NavMesh.SamplePosition(p.petunjuk[0].transform.position, out var t, 2, -1); NavMesh.CalculatePath(h.position, t.position, -1, j);
        Debug.Log($"UKUR exe batcher {u.useSRPBatcher}/{GraphicsSettings.useScriptableRenderPipelineBatching} rute {j.status} mouse {Mouse.current?.native} keyboard {Keyboard.current?.native}"); Application.Quit();
    }
}
