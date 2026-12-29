using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.Rendering; using UnityEngine.Rendering.Universal;
/// Uji impor: pasang URP, impor model Blender, potret hasilnya. Unity -batchmode -executeMethod Uji.Potret
public static class Uji {
    const string M = "Assets/Model/", S = "Assets/Setelan/";
    public static void PasangURP() {
        // DirectX 12 + SRP Batcher menukar tekstur antar-benda di RTX 3050 ini
        PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.StandaloneWindows64, false); PlayerSettings.SetGraphicsAPIs(BuildTarget.StandaloneWindows64, new[] { GraphicsDeviceType.Direct3D11 });
        if (GraphicsSettings.defaultRenderPipeline) return;
        var r = ScriptableObject.CreateInstance<UniversalRendererData>();
        r.postProcessData = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset");
        AssetDatabase.CreateAsset(r, S + "Renderer.asset");
        var u = UniversalRenderPipelineAsset.Create(r); u.supportsHDR = true; u.msaaSampleCount = 4; u.shadowDistance = 45;
        AssetDatabase.CreateAsset(u, S + "URP.asset"); GraphicsSettings.defaultRenderPipeline = u; QualitySettings.renderPipeline = u; PlayerSettings.colorSpace = ColorSpace.Linear; AssetDatabase.SaveAssets();
    }
    static Material Bahan(string n) {
        var ada = AssetDatabase.LoadAssetAtPath<Material>(M + n + ".mat"); if (ada) return ada;
        var m = new Material(Shader.Find("Universal Render Pipeline/Lit")); m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>(M + n + "_warna.png")); m.SetFloat("_Smoothness", .15f);
        var e = AssetDatabase.LoadAssetAtPath<Texture2D>(M + n + "_nyala.png"); if (e) { m.EnableKeyword("_EMISSION"); m.SetTexture("_EmissionMap", e); m.SetColor("_EmissionColor", Color.white); m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None; }
        AssetDatabase.CreateAsset(m, M + n + ".mat"); return m;
    }
    static GameObject Taruh(string n, Vector3 p, float y) {
        var g = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(M + n + ".fbx")); g.transform.SetPositionAndRotation(p, Quaternion.Euler(0, y, 0) * g.transform.rotation);
        var b = Bahan(n); foreach (var r in g.GetComponentsInChildren<Renderer>()) { r.sharedMaterials = r.sharedMaterials.Select(_ => b).ToArray(); Debug.Log($"UKUR {n} ukuran {r.bounds.size} pusat {r.bounds.center}"); }
        return g;
    }
    public static void Potret() {
        PasangURP(); EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects);
        var l = Object.FindAnyObjectByType<Light>(); l.shadows = LightShadows.Soft; l.intensity = 1.6f; l.color = new Color(1, .95f, .85f); l.transform.rotation = Quaternion.Euler(45, 30, 0);
        RenderSettings.ambientMode = AmbientMode.Trilight; RenderSettings.ambientSkyColor = new Color(.62f, .72f, .85f); RenderSettings.ambientEquatorColor = new Color(.6f, .58f, .55f); RenderSettings.ambientGroundColor = new Color(.35f, .33f, .3f);
        var t = GameObject.CreatePrimitive(PrimitiveType.Plane); t.transform.localScale = Vector3.one * 4; var a = new Material(Shader.Find("Universal Render Pipeline/Lit")); a.color = new Color(.4f, .42f, .45f); t.GetComponent<Renderer>().sharedMaterial = a;
        Taruh("kafe", new Vector3(0, 0, 2.5f), 0);
        var ctrl = Animasi(); var nama = new[] { "Walking", "Yelling_While_Standing", "Dizzy_Idle", "Stand_To_Sit", "Looking_Through_Files_Low" }; var waktu = new[] { .4f, .4f, .5f, 1, .4f };
        for (var i = 0; i < nama.Length; i++) {
            var g = Taruh("tokoh", new Vector3(-2.4f + 1.2f * i, 0, -1.8f), 180); var an = g.GetComponent<Animator>(); an.runtimeAnimatorController = ctrl; an.applyRootMotion = false; an.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            var h = g.GetComponentsInChildren<Transform>().First(o => o.name.EndsWith("Hips")); var s = "";
            for (var j = 0; j < 4; j++) { an.Play(nama[i], 0, j / 4f); an.Update(0); s += g.transform.InverseTransformPoint(h.position).ToString("0.00") + " "; }
            an.Play(nama[i], 0, waktu[i]); an.Update(0); Debug.Log($"UKUR pinggul {nama[i]} {s}");
        }
        var c = Camera.main; c.fieldOfView = 40; c.transform.position = new Vector3(2.2f, 1.6f, -7.2f); c.transform.LookAt(new Vector3(0, 1.3f, 0));
        var f = 0; EditorApplication.update += () => { EditorApplication.QueuePlayerLoopUpdate(); if (++f == 10) { Foto(c, "uji.png"); Debug.Log("UKUR selesai " + SystemInfo.graphicsDeviceType); EditorApplication.Exit(0); } };
    }
    /// Satu keadaan per gerakan Mixamo; skrip memilihnya lewat nama.
    public static RuntimeAnimatorController Animasi(string fbx = "tokoh", string awal = "Look_Around") {
        var c = UnityEditor.Animations.AnimatorController.CreateAnimatorControllerAtPath(S + char.ToUpper(fbx[0]) + fbx[1..] + ".controller"); var m = c.layers[0].stateMachine;
        foreach (var k in AssetDatabase.LoadAllAssetsAtPath(M + fbx + ".fbx").OfType<AnimationClip>().Where(k => !k.name.StartsWith("__"))) { var s = m.AddState(k.name); s.motion = k; if (k.name == awal) m.defaultState = s; }
        return c;
    }
    public static void Foto(Camera c, string file) {
        var rt = new RenderTexture(1600, 900, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; c.targetTexture = rt; c.Render(); RenderTexture.active = rt; var x = new Texture2D(1600, 900); x.ReadPixels(new Rect(0, 0, 1600, 900), 0, 0); File.WriteAllBytes(file, x.EncodeToPNG()); c.targetTexture = null; RenderTexture.active = null;
    }
}
