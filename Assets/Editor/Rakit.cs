using System.Collections.Generic; using System.IO; using System.Linq; using System.Text.RegularExpressions; using Unity.AI.Navigation; using UnityEditor; using UnityEditor.Events; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.AI; using UnityEngine.EventSystems; using UnityEngine.InputSystem.UI; using UnityEngine.Rendering; using UnityEngine.Rendering.Universal; using UnityEngine.UI;
/// Merakit seluruh adegan dari model Blender. Menu: Neko > Rakit ulang adegan. Menjalankannya menimpa Assets/Adegan/Main.unity.
public static class Rakit {
    const string M = "Assets/Model/", G = "Assets/Gambar/", B = "Assets/Bahan/", ADEGAN = "Assets/Adegan/Main.unity";
    /// Koordinat Blender (x, y, z) ke Unity.
    static Vector3 P(float x, float y, float z = 0) => new(-x, z, -y);
    static T Muat<T>(string p) where T : Object { var a = AssetDatabase.LoadAssetAtPath<T>(p); if (!a) throw new System.Exception("GAGAL aset tidak ada: " + p); return a; }
    public static void Otomatis() { try { Semua(); EditorApplication.Exit(0); } catch (System.Exception e) { Debug.Log("GAGAL " + e); EditorApplication.Exit(4); } }
    [MenuItem("Neko/Rakit ulang adegan")]
    public static void Semua() {
        Uji.PasangURP(); EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        Cahaya(); Kota(); Batas(); Fisika(); var kelopak = Particle("kelopak", 30, 7, .12f, new Vector3(60, 1, 16), P(5, 0, 7.5f), true); kelopak.transform.rotation = Quaternion.Euler(90, 0, 0);
        var pemain = BuatPemain(); var kucing = BuatKucing(); var petunjuk = BuatPetunjuk();
        var nav = new GameObject("NavMesh").AddComponent<NavMeshSurface>(); nav.useGeometry = NavMeshCollectGeometry.PhysicsColliders; nav.layerMask = 1; nav.BuildNavMesh(); AssetDatabase.CreateAsset(nav.navMeshData, "Assets/Adegan/NavMesh.asset");
        var jejak = new GameObject("JejakPanah").AddComponent<JejakPanah>(); jejak.dari = pemain.transform; jejak.panah = Papan("panah", .26f, true); jejak.panah.transform.SetParent(jejak.transform); jejak.panah.SetActive(false);
        var I = new GameObject("Permainan").AddComponent<Permainan>(); I.pemain = pemain; I.kucing = kucing; I.jejak = jejak; I.petunjuk = petunjuk; I.bulu = petunjuk[3].transform; Belanja(I); I.balon = BuatBalon("balon_neko"); I.balonKetemu = BuatBalon("balon_ketemu"); Antarmuka(I, BuatSuara(kucing));
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(), ADEGAN); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ADEGAN, true) }; AssetDatabase.SaveAssets();
        Debug.Log("UKUR adegan jadi, benda " + Object.FindObjectsByType<Transform>().Length + ", navmesh segitiga " + NavMesh.CalculateTriangulation().indices.Length / 3);
    }
    // ---------- bahan ----------
    static Material Lit(string n, Color c, Texture t = null, float halus = .15f) {
        var m = AssetDatabase.LoadAssetAtPath<Material>(B + n + ".mat"); if (!m) { m = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(m, B + n + ".mat"); }
        m.SetColor("_BaseColor", c); m.SetTexture("_BaseMap", t); m.SetFloat("_Smoothness", halus); return m;
    }
    static void Tembus(Material m) { m.SetFloat("_Surface", 1); m.SetFloat("_ZWrite", 0); m.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha); m.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha); m.SetFloat("_SrcBlendAlpha", 1); m.SetFloat("_DstBlendAlpha", (float)BlendMode.OneMinusSrcAlpha); m.SetOverrideTag("RenderType", "Transparent"); m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT"); m.renderQueue = 3000; }
    static Material Polos(string n, string gambar, string shader = "Universal Render Pipeline/Unlit") {
        var p = B + n + ".mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(p); if (!m) { m = new Material(Shader.Find(shader)); AssetDatabase.CreateAsset(m, p); }
        m.SetTexture("_BaseMap", Muat<Texture2D>(G + gambar + ".png")); m.SetFloat("_Cull", 0); Tembus(m); return m;
    }
    static Material Bahan(string n) {
        if (n == "kaca") { var k = Lit("kaca", new Color(.62f, .78f, .85f, .22f), null, .92f); Tembus(k); return k; }
        if (n == "kabel") return Lit(n, new Color(.05f, .05f, .06f));
        if (n.StartsWith("jalan_")) {
            var j = n[6..]; Texture2D t = null; var c = new Color(.62f, .62f, .6f);
            if (j == "aspal") { t = Muat<Texture2D>(G + "asphalt_02_diff.jpg"); c = new Color(1.65f, 1.62f, 1.6f); } else if (j is "trotoar" or "kerb" or "beton") { t = Muat<Texture2D>(G + "concrete_pavement_diff.jpg"); c = new Color(.95f, .92f, .87f); }
            else if (j == "marka") { t = Muat<Texture2D>(G + "marka_diff.jpg"); c = new Color(1.15f, 1.15f, 1.12f); } else if (j == "ubin_kuning") c = new Color(.92f, .7f, .16f); else if (j == "tanah") c = new Color(.36f, .4f, .24f); else if (j == "besi_tutup") c = new Color(.25f, .25f, .27f);
            var m = Lit(n, c, t, j == "aspal" ? .22f : .1f); if (t) m.SetTextureScale("_BaseMap", Vector2.one * .4f); return m;
        }
        var b = Lit(n, Color.white, Muat<Texture2D>(M + n + "_warna.png")); var e = AssetDatabase.LoadAssetAtPath<Texture2D>(M + n + "_nyala.png");
        if (e) { b.EnableKeyword("_EMISSION"); b.SetTexture("_EmissionMap", e); b.SetColor("_EmissionColor", Color.white * 1.1f); b.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None; }
        if (n.StartsWith("PH_") || n is "SM_a" or "PR_rumput") b.SetFloat("_Cull", 0);
        return b;
    }
    // ---------- dunia ----------
    static void Cahaya() {
        var l = new GameObject("Matahari").AddComponent<Light>(); l.type = LightType.Directional; l.shadows = LightShadows.Soft; l.intensity = 2.1f; l.color = new Color(1, .9f, .74f); l.transform.rotation = Quaternion.Euler(44, 118, 0); RenderSettings.sun = l;
        var s = AssetDatabase.LoadAssetAtPath<Material>(B + "langit.mat"); if (!s) { s = new Material(Shader.Find("Skybox/Procedural")); AssetDatabase.CreateAsset(s, B + "langit.mat"); }
        s.shader = Muat<Shader>("Assets/Setelan/LangitAwan.shader"); s.SetVector("_Matahari", -l.transform.forward); RenderSettings.skybox = s;
        RenderSettings.ambientMode = AmbientMode.Trilight; RenderSettings.ambientSkyColor = new Color(.86f, .95f, 1.08f); RenderSettings.ambientEquatorColor = new Color(.86f, .8f, .74f); RenderSettings.ambientGroundColor = new Color(.56f, .5f, .45f);
        RenderSettings.fog = true; RenderSettings.fogMode = FogMode.ExponentialSquared; RenderSettings.fogDensity = .013f; RenderSettings.fogColor = new Color(.78f, .85f, .92f);
        AssetDatabase.DeleteAsset("Assets/Setelan/Efek.asset"); var v = new GameObject("Efek").AddComponent<Volume>(); var p = ScriptableObject.CreateInstance<VolumeProfile>(); AssetDatabase.CreateAsset(p, "Assets/Setelan/Efek.asset"); v.sharedProfile = p;
        void Tambah<T>(System.Action<T> atur) where T : VolumeComponent { var c = p.Add<T>(true); c.name = typeof(T).Name; c.SetAllOverridesTo(false); atur(c); AssetDatabase.AddObjectToAsset(c, p); }
        Tambah<Tonemapping>(c => c.mode.Override(TonemappingMode.Neutral)); Tambah<Bloom>(c => { c.threshold.Override(1.05f); c.intensity.Override(.35f); c.scatter.Override(.6f); }); Tambah<ColorAdjustments>(c => { c.postExposure.Override(.12f); c.contrast.Override(8); c.saturation.Override(10); }); Tambah<Vignette>(c => c.intensity.Override(.2f));
    }
    static void Kota() {
        var k = (GameObject)PrefabUtility.InstantiatePrefab(Muat<GameObject>(M + "kota.fbx")); k.name = "Kota"; k.transform.rotation = Quaternion.Euler(0, 180, 0); var bahan = new Dictionary<string, Material>(); var n = 0;
        // Sakura aslinya tersembunyi di belakang gedung: tanam juga di tepi trotoar, dan ganti sebagian pohon hijau di belakang
        var sakura = k.GetComponentsInChildren<MeshRenderer>().First(x => x.name == "PH_sakura__0"); foreach (var x in k.GetComponentsInChildren<MeshRenderer>().Where(x => x.name is "PH_a__0" or "PH_b__1" or "PH_c__0")) { x.GetComponent<MeshFilter>().sharedMesh = sakura.GetComponent<MeshFilter>().sharedMesh; x.sharedMaterials = sakura.sharedMaterials; }
        foreach (var (x, y, u, d) in new[] { (-16.7f, -3.15f, .78f, 40f), (-5.3f, -3.2f, .7f, 200f), (4.4f, -3.1f, .84f, 115f), (14.3f, -3.25f, .72f, 310f), (20.6f, -3.1f, .8f, 75f), (30.1f, -3.2f, .74f, 160f), (9.3f, 3.0f, .62f, 250f), (-20.9f, 3.0f, .6f, 20f) }) { var t = Object.Instantiate(sakura.gameObject, k.transform).transform; t.name = "PH_sakura tepi"; t.SetPositionAndRotation(P(x, y, .1f), Quaternion.Euler(0, d, 0) * sakura.transform.rotation); t.localScale = sakura.transform.localScale * u; var h = new GameObject("tabrak sakura"); h.transform.SetParent(k.transform); h.transform.position = P(x, y, 1.6f); var c = h.AddComponent<CapsuleCollider>(); c.height = 3; c.radius = .24f; }
        foreach (var r in k.GetComponentsInChildren<MeshRenderer>()) {
            r.sharedMaterials = r.sharedMaterials.Select(x => Regex.Replace(x.name, @"\.\d+$", "")).Select(x => bahan.TryGetValue(x, out var m) ? m : bahan[x] = Bahan(x)).ToArray(); n++; var g = r.gameObject; var j = r.name; g.isStatic = !j.StartsWith("PR_cone") && !j.StartsWith("PH_sakura");
            if (j.StartsWith("BGN_") && r.bounds.min.y > .2f) r.transform.position += Vector3.down * (r.bounds.min.y + .04f);   // deretan belakang tadinya melayang 0,5-1 m
            if (j.StartsWith("BGN_") || j.StartsWith("jalan")) g.AddComponent<MeshCollider>();
            else if (j.StartsWith("PH_") || j.StartsWith("PR_tiang") || j.StartsWith("PR_rambu")) { var h = new GameObject("tabrak " + j); h.transform.SetParent(k.transform); h.transform.position = r.transform.position + Vector3.up * 1.5f; var c = h.AddComponent<CapsuleCollider>(); c.height = 3; c.radius = j.StartsWith("PH_") ? .28f : .16f; }
            else if (j.StartsWith("PR_cone")) { g.AddComponent<MeshCollider>().convex = true; g.AddComponent<Rigidbody>().mass = 1.2f; }
            else if (j.StartsWith("PR_rumput") || j.StartsWith("kabel") || j.StartsWith("gunung") || j.StartsWith("plang")) { if (!j.StartsWith("plang")) r.shadowCastingMode = ShadowCastingMode.Off; }
            else g.AddComponent<BoxCollider>();
            if (j.StartsWith("plang")) Halang("papan poster", r.bounds.center, r.bounds.size + new Vector3(.06f, 0, .06f));
            if (j.StartsWith("van")) Debug.Log($"UKUR van {r.bounds.center} ukuran {r.bounds.size}"); if (j.StartsWith("plang")) Debug.Log($"UKUR plang {r.bounds.center} ukuran {r.bounds.size}");
        }
        // Kota berlanjut di luar batas main (tanpa collider, makin jauh makin berkabut). Jalan digeser; bangunan diputar 180 derajat supaya urutannya tidak berulang
        var luar = new GameObject("Kota luar batas").transform;
        void Salin(Transform a, Vector3 pos, Quaternion rot) { var c = new GameObject(a.name); c.transform.SetParent(luar); c.transform.SetPositionAndRotation(pos, rot); c.transform.localScale = a.lossyScale; c.AddComponent<MeshFilter>().sharedMesh = a.GetComponent<MeshFilter>().sharedMesh; var r = c.AddComponent<MeshRenderer>(); var q = a.GetComponent<MeshRenderer>(); r.sharedMaterials = q.sharedMaterials; r.shadowCastingMode = q.shadowCastingMode; }
        foreach (var r in k.GetComponentsInChildren<MeshRenderer>()) {
            var a = r.transform; var j = a.name; var putar = Quaternion.Euler(0, 180, 0);
            foreach (var x in new[] { 34f, -24f }) {
                var arah = Mathf.Sign(x - 5);
                if (j.StartsWith("jalan")) Salin(a, a.position + P(102 * arah, 0), a.rotation);
                else if (j.StartsWith("PR_tiang") || j.StartsWith("kabel")) { Salin(a, a.position + P(58 * arah, 0), a.rotation); Salin(a, a.position + P(116 * arah, 0), a.rotation); }
                else if (j.StartsWith("BGN_")) { Salin(a, putar * (a.position - P(x, 0)) + P(x, 0), putar * a.rotation); Salin(a, a.position + P(116 * arah, 0), a.rotation); }
                else if (j.StartsWith("PH_") || j.StartsWith("VM_") || j.StartsWith("SM_")) Salin(a, putar * (a.position - P(x, 0)) + P(x, 0), putar * a.rotation);
            }
        }
        // Tanah di sela dan di belakang gedung, tepat di bawah permukaan jalan
        var bawah = GameObject.CreatePrimitive(PrimitiveType.Plane); bawah.name = "jalan bawah"; Object.DestroyImmediate(bawah.GetComponent<Collider>()); bawah.transform.SetParent(luar); bawah.transform.position = new Vector3(0, -.06f, 0); bawah.transform.localScale = new Vector3(40, 1, 10); bawah.GetComponent<Renderer>().sharedMaterial = Bahan("jalan_tanah");
        Debug.Log($"UKUR kota {n} benda {bahan.Count} bahan");
    }
    static void Batas() {
        void T(Vector3 a, Vector3 b) { var g = new GameObject("Batas"); g.transform.position = (a + b) / 2; var s = b - a; g.AddComponent<BoxCollider>().size = new Vector3(Mathf.Abs(s.x), Mathf.Abs(s.y), Mathf.Abs(s.z)); }
        T(P(-23, -9), P(-22.5f, 9, 4)); T(P(32.5f, -9), P(33, 9, 4)); T(P(-23, 4.9f), P(33, 5.4f, 4)); T(P(-23, -5.8f), P(33, -6.3f, 4));
    }
    /// Salinan satu benda dari barang.fbx, warna per bahan dari barang.json.
    static GameObject Barang(string n, Transform induk, Vector3 pos, float skala = 1) {
        var a = Muat<GameObject>(M + "barang.fbx").transform.Find(n); var w = new GameObject(n).transform; w.SetParent(induk, false); w.localPosition = pos; var c = Object.Instantiate(a.gameObject, w).transform; c.name = "model"; c.localPosition = Vector3.zero; w.localScale = Vector3.one * skala;
        var teks = File.ReadAllText(M + "barang.json"); var r = c.GetComponent<MeshRenderer>();
        r.sharedMaterials = r.sharedMaterials.Select(x => { var b = Regex.Replace(x.name, @"\.\d+$", ""); var v = Regex.Match(teks, "\"" + b + "\": \\[([^\\]]+)").Groups[1].Value.Split(',').Select(y => float.Parse(y, System.Globalization.CultureInfo.InvariantCulture)).ToArray(); var m = Lit("b_" + b, new Color(v[0], v[1], v[2]), null, b is "nasi" or "nori" ? .1f : .55f); if (b.StartsWith("emas") || b == "logam") { m.SetFloat("_Metallic", .35f); } return m; }).ToArray(); return w.gameObject;
    }
    static void Fisika() {
        var induk = new GameObject("Kardus dan kaleng").transform; var kardus = Lit("kardus", Color.white, Muat<Texture2D>(G + "kardus.png"));
        void Buat(PrimitiveType t, Vector3 p, Vector3 s, float r, float massa, Material m) { var g = GameObject.CreatePrimitive(t); g.name = m.name; g.transform.SetParent(induk); g.transform.SetPositionAndRotation(p, Quaternion.Euler(0, r, 0)); g.transform.localScale = s; g.GetComponent<Renderer>().sharedMaterial = m; g.AddComponent<Rigidbody>().mass = massa; g.layer = 2; }
        foreach (var (x, y, z, s, r) in new[] { (7.1f, -4.7f, .32f, .42f, 12f), (7.55f, -4.95f, .3f, .36f, -21f), (7.3f, -4.8f, .72f, .33f, 38f), (12.9f, 3.1f, .32f, .4f, -8f), (13.3f, 3.35f, .3f, .34f, 27f), (-15.4f, -4.6f, .32f, .42f, 5f), (-15.0f, -4.85f, .3f, .35f, 50f) }) Buat(PrimitiveType.Cube, P(x, y, z), new Vector3(s, s * .8f, s * .9f), r, .8f, kardus);
        foreach (var (x, y) in new[] { (5.4f, 3.0f), (5.62f, 3.12f), (5.5f, 3.3f), (-3.1f, 3.2f), (24.6f, 3.2f), (24.9f, 3.05f) }) { var g = Barang("kaleng", induk, P(x, y, .16f), 1.15f); g.layer = 2; var c = g.AddComponent<CapsuleCollider>(); c.center = Vector3.up * .06f; c.radius = .036f; c.height = .12f; g.AddComponent<Rigidbody>().mass = .15f; }
    }
    static ParticleSystem Particle(string gambar, float laju, float umur, float ukuran, Vector3 kotak, Vector3 p, bool terus) {
        var s = new GameObject("Particle " + gambar).AddComponent<ParticleSystem>(); s.transform.position = p; var m = s.main; m.startLifetime = umur; m.startSize = new ParticleSystem.MinMaxCurve(ukuran * .6f, ukuran * 1.3f); m.startRotation = new ParticleSystem.MinMaxCurve(0, 6.28f); m.simulationSpace = ParticleSystemSimulationSpace.World; m.playOnAwake = m.loop = terus; m.prewarm = terus; m.maxParticles = 400;
        var e = s.emission; var b = s.shape; b.enabled = true; var r = s.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = Polos("p_" + gambar, gambar, "Universal Render Pipeline/Particles/Unlit"); r.shadowCastingMode = ShadowCastingMode.Off;
        if (terus) { e.rateOverTime = laju; m.startSpeed = .5f; m.gravityModifier = .035f; b.shapeType = ParticleSystemShapeType.Box; b.scale = new Vector3(kotak.x, kotak.z, kotak.y); var a = s.noise; a.enabled = true; a.strength = .45f; a.frequency = .35f; var o = s.rotationOverLifetime; o.enabled = true; o.z = new ParticleSystem.MinMaxCurve(-1.6f, 1.6f); }
        else { e.rateOverTime = 0; e.SetBursts(new[] { new ParticleSystem.Burst(0, (short)laju) }); m.duration = 1; m.startSpeed = new ParticleSystem.MinMaxCurve(.5f, 1.4f); b.shapeType = ParticleSystemShapeType.Hemisphere; b.radius = .1f; var c = s.colorOverLifetime; c.enabled = true; var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, new[] { new GradientAlphaKey(.8f, 0), new GradientAlphaKey(0, 1) }); c.color = g; }
        return s;
    }
    // ---------- tokoh ----------
    static Pemain BuatPemain() {
        var g = new GameObject("Pemain") { layer = 6, tag = "Player" }; g.transform.SetPositionAndRotation(P(-7.6f, 2.55f, .12f), Quaternion.Euler(0, 90, 0));
        var c = g.AddComponent<CharacterController>(); c.height = 1.4f; c.radius = .3f; c.center = new Vector3(0, .72f, 0); c.stepOffset = .22f; c.minMoveDistance = 0; c.skinWidth = .02f;
        var t = Object.Instantiate(Muat<GameObject>(M + "tokoh.fbx"), g.transform); t.name = "Tokoh"; t.transform.localPosition = Vector3.zero; t.transform.localRotation = Quaternion.identity; var a = t.GetComponent<Animator>(); a.runtimeAnimatorController = Uji.Animasi(); a.applyRootMotion = false; a.cullingMode = AnimatorCullingMode.AlwaysAnimate;   // bunyi langkah membaca posisi kaki
       
        var p = g.AddComponent<Pemain>(); p.anim = a; p.tubuh = t.GetComponentsInChildren<Renderer>(); foreach (var r in p.tubuh) { r.sharedMaterial = Bahan("tokoh"); ((SkinnedMeshRenderer)r).updateWhenOffscreen = true; }
        p.kepala = t.GetComponentsInChildren<Transform>().First(x => x.name.EndsWith("Head"));
        var k = new GameObject("Kamera") { tag = "MainCamera" }.AddComponent<Camera>(); k.fieldOfView = 55; k.nearClipPlane = .05f; k.farClipPlane = 900; k.gameObject.AddComponent<AudioListener>(); k.GetUniversalAdditionalCameraData().renderPostProcessing = true; p.kamera = k.transform; p.debu = Particle("debu", 10, .5f, .22f, default, g.transform.position, false); p.debu.transform.SetParent(g.transform); k.transform.SetPositionAndRotation(P(-5, 1.6f, 1.5f), Quaternion.Euler(8, 95, 0)); return p;
    }
    static Kucing BuatKucing() {
        var g = new GameObject("Kucing") { layer = 6 }; g.transform.position = P(-8.9f, .5f, .02f); var a = g.AddComponent<NavMeshAgent>(); a.speed = 4.2f; a.acceleration = 14; a.angularSpeed = 720; a.radius = .18f; a.height = .5f; var k = g.AddComponent<Kucing>();
        var m = Object.Instantiate(Muat<GameObject>(M + "kucing.fbx"), g.transform); m.name = "model"; k.anim = m.GetComponent<Animator>(); k.anim.runtimeAnimatorController = Uji.Animasi("kucing", "Tidur"); k.anim.applyRootMotion = false; k.anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
        var ku = m.GetComponentInChildren<SkinnedMeshRenderer>(); ku.updateWhenOffscreen = true; k.kulit = ku; k.melek = Lit("kucing_melek", Color.white, Muat<Texture2D>(M + "kucing_badan.jpg"), .1f); k.merem = Lit("kucing_merem", Color.white, Muat<Texture2D>(M + "kucing_merem.jpg"), .1f); var rambut = Lit("kucing_bulu", Color.white, Muat<Texture2D>(M + "kucing_bulu.png"), .1f); rambut.SetFloat("_AlphaClip", 1); rambut.SetFloat("_Cutoff", .4f); rambut.SetFloat("_Cull", 0); rambut.EnableKeyword("_ALPHATEST_ON"); rambut.renderQueue = 2450;
        ku.sharedMaterials = ku.sharedMaterials.Select(x => x.name.StartsWith("bulu") ? rambut : k.melek).ToArray(); Debug.Log($"UKUR kucing {ku.bounds.size} tulang {ku.bones.Length} bahan {ku.sharedMaterials.Length}");
        k.debu = Particle("debu", 14, .7f, .3f, default, g.transform.position, false); k.debu.transform.SetParent(g.transform);
        k.daerah = Rect.MinMaxRect(-31, -3.5f, 21, 5.2f); var tanda = new[] { ("BGN_kafe_bata__0", "kafe bata"), ("BGN_barber__0", "tukang cukur"), ("BGN_udon__0", "toko udon"), ("BGN_lawson__0", "Lawson"), ("BGN_oranye__0", "toko oranye"), ("BGN_awning_biru__0", "kedai beratap biru"), ("van__0", "van merah muda") }.Select(x => (GameObject.Find(x.Item1).GetComponent<Renderer>().bounds.center, x.Item2)).ToArray(); k.tanda = tanda.Select(x => new Vector3(x.center.x, 0, x.center.z)).ToArray(); k.namaTanda = tanda.Select(x => x.Item2).ToArray();
        k.balonNya = BuatBalon("balon_nya"); k.balonHuh = BuatBalon("balon_huh"); foreach (var b in new[] { k.balonNya, k.balonHuh }) b.geser = new Vector3(.25f, .85f, 0); return k;
    }
    static GameObject Papan(string gambar, float s, bool rebah) {
        var g = new GameObject(gambar); var q = GameObject.CreatePrimitive(PrimitiveType.Quad); Object.DestroyImmediate(q.GetComponent<Collider>()); q.transform.SetParent(g.transform, false); var t = Muat<Texture2D>(G + gambar + ".png"); q.transform.localScale = new Vector3(s, s * t.height / t.width, 1);
        if (rebah) q.transform.localRotation = Quaternion.Euler(90, 0, 0); var r = q.GetComponent<Renderer>(); r.sharedMaterial = Polos("g_" + gambar, gambar); r.shadowCastingMode = ShadowCastingMode.Off; return g;
    }
    static Balon BuatBalon(string gambar) { var g = Papan(gambar, .85f, false); var b = g.AddComponent<Balon>(); b.gambar = g.GetComponentInChildren<Renderer>(); return b; }
    static Petunjuk[] BuatPetunjuk() {
        Petunjuk B_(string n, Vector3 p, string nama, string isi, string gerak, float mulai, float lama) { var g = new GameObject(n); g.transform.position = p; var c = g.AddComponent<Petunjuk>(); (c.nama, c.catatan, c.gerak, c.mulai, c.lama) = (nama, isi, gerak, mulai, lama); return c; }
        var a = B_("1 Poster", P(-9.75f, 2.45f, .13f), "poster", "迷いねこ! Kucing calico gendut, selalu cemberut. Terakhir terlihat di jalan ini. Pancing dia dengan makanan kesukaannya.", "Running_Tired", 3, 3.4f);
        var b = B_("2 Jejak kaki", P(-1.5f, -4.0f, .13f), "jejak kaki", "Jejak kaki kecil. Arahnya ke {arah}.", "Looking_Through_Files_Low", 3, 3);
        for (var i = 0; i < 7; i++) { var j = Papan("jejak", .24f, true); j.transform.SetParent(b.transform); j.transform.SetPositionAndRotation(P(-2.4f + i * .34f, -4.0f + (i % 2) * .22f - .11f, .14f + i * .0005f), Quaternion.Euler(0, -90 + (i % 3 - 1) * 9, 0)); }
        var c = B_("3 Mangkuk", P(12.2f, -4.75f, .12f), "mangkuk", "{sisa}", "Looking_Through_Files_Low", 3, 3);
        Barang("mangkuk", c.transform, Vector3.zero, 1.25f);
        var d = B_("4 Bulu", P(20.6f, 3.45f, .13f), "gumpalan bulu", "Bulu oranye, hitam, dan putih, masih hangat. Dia tidur di dekat sini!", "Looking_Through_Files_Low", 3, 3);
        for (var i = 0; i < 5; i++) { var h = Papan("bulu", .42f, false); h.transform.SetParent(d.transform, false); h.transform.localPosition = Vector3.up * .1f; h.transform.localRotation = i < 3 ? Quaternion.Euler(0, i * 60, 0) : Quaternion.Euler(65, i * 90, 0); }   // gumpalan dari kartu helai bersilangan
        var e = B_("5 Catatan pemilik kafe", P(-4.3f, 2.75f, .13f), "catatan pemilik kafe", "\"Kucing itu? Dia tidak pernah mau {bukan}. Kalau dia makan, jangan ada yang bergerak!\"", "Look_Around", 11.4f, 2.6f);
        var n = Papan("catatan", .55f, false); n.transform.SetParent(e.transform); n.transform.SetPositionAndRotation(P(-4.3f, 3.2f, .85f), Quaternion.Euler(12, 180, 0)); Halang("papan catatan", P(-4.3f, 3.16f, .8f), new Vector3(.62f, 1.4f, .3f)); foreach (var x in new[] { -.2f, .2f }) { var kk = GameObject.CreatePrimitive(PrimitiveType.Cube); kk.name = "kaki papan"; kk.transform.SetParent(e.transform); kk.transform.SetPositionAndRotation(n.transform.position + n.transform.rotation * new Vector3(x, -.3f, .03f), n.transform.rotation); kk.transform.localScale = new Vector3(.035f, .95f, .03f); kk.GetComponent<Renderer>().sharedMaterial = Lit("kayu", new Color(.45f, .3f, .18f)); }
        return new[] { a, b, c, d, e };
    }
    static void Halang(string n, Vector3 p, Vector3 uk) { var g = new GameObject("halang " + n); g.transform.position = p; g.AddComponent<BoxCollider>().size = uk; }
    static void Belanja(Permainan I) {
        Material Isi(string n, float terang) { var t = Muat<Texture2D>(M + "toko.png"); var m = Lit(n, Color.white, t, .3f); m.EnableKeyword("_EMISSION"); m.SetTexture("_EmissionMap", t); m.SetColor("_EmissionColor", Color.white * terang); m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None; return m; }
        foreach (var r in Object.FindObjectsByType<MeshRenderer>().Where(x => x.name.StartsWith("BGN_lawson")).ToArray()) { var isi = new GameObject("isi toko"); isi.transform.rotation = r.transform.rotation * Quaternion.Inverse(GameObject.Find("BGN_lawson__0").transform.rotation) * Quaternion.Euler(0, 180, 0); isi.transform.position = r.transform.position + isi.transform.rotation * new Vector3(0, -5.35f, -2.75f); Object.Instantiate(Muat<GameObject>(M + "toko.fbx"), isi.transform, false); var q = isi.GetComponentInChildren<MeshRenderer>(); q.sharedMaterials = q.sharedMaterials.Select(x => x.name.StartsWith("toko_terang") ? Isi("toko_terang", .85f) : Isi("toko", .3f)).ToArray(); Debug.Log($"UKUR isi toko {q.bounds.center} {q.bounds.size} gedung {r.bounds.center} {r.bounds.size}"); }
        var b = GameObject.Find("BGN_lawson__0").GetComponent<Renderer>().bounds; I.toko = new GameObject("Toko").transform; I.toko.position = new Vector3(b.center.x, .13f, P(0, 3.2f).z); Debug.Log($"UKUR toko {I.toko.position}");
        var w = new GameObject("Koin").transform; I.koin = new[] { (7.9f, -4.55f), (-14.5f, -4.4f), (13.7f, 2.95f), (24.2f, 2.9f), (-3.4f, 3.0f), (16.5f, -4.6f), (-19.6f, 2.9f), (1.2f, -4.5f), (29.4f, 2.9f), (-9.5f, -4.4f) }.Select(p => Barang("koin", w, P(p.Item1, p.Item2, .5f)).transform).ToArray();
        I.modelUmpan = new[] { "ikan", "susu", "onigiri" }.Select(n => { var g = Barang(n, null, Vector3.zero, 1.1f); g.SetActive(false); return g; }).ToArray(); I.gambarUmpan = new[] { "ikan", "susu", "onigiri" }.Select(n => Muat<Sprite>(G + "i_" + n + ".png")).ToArray();
    }
    // ---------- antarmuka ----------
    static Suara BuatSuara(Kucing k) {
        var s = new GameObject("Suara").AddComponent<Suara>(); s.klip = AssetDatabase.FindAssets("t:AudioClip", new[] { "Assets/Suara" }).Select(x => Muat<AudioClip>(AssetDatabase.GUIDToAssetPath(x))).ToArray(); Debug.Log("UKUR suara " + s.klip.Length);
        s.datar = s.gameObject.AddComponent<AudioSource>(); s.datar.playOnAwake = false;
        var j = s.gameObject.AddComponent<AudioSource>(); j.clip = s.klip.First(x => x.name == "suasana"); j.loop = true; j.volume = .3f;
        k.mulut = k.gameObject.AddComponent<AudioSource>(); k.mulut.playOnAwake = false; k.mulut.spatialBlend = 1; k.mulut.minDistance = 3; k.mulut.maxDistance = 40; k.mulut.dopplerLevel = 0; return s;
    }
    static void Antarmuka(Permainan I, Suara suara) {
        new GameObject("EventSystem", typeof(EventSystem), typeof(InputSystemUIInputModule));
        var k = new GameObject("Antarmuka", typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster)); k.GetComponent<Canvas>().renderMode = RenderMode.ScreenSpaceOverlay; var s = k.GetComponent<CanvasScaler>(); s.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; s.referenceResolution = new Vector2(1920, 1080); s.matchWidthOrHeight = 1;
        RectTransform Kotak(string n, Transform induk, Vector2 jangkar, Vector2 pos, Vector2 uk) { var r = new GameObject(n, typeof(RectTransform)).GetComponent<RectTransform>(); r.SetParent(induk, false); r.anchorMin = r.anchorMax = r.pivot = jangkar; r.anchoredPosition = pos; r.sizeDelta = uk; return r; }
        GameObject Layar(string n, float gelap) { var r = Kotak(n, k.transform, Vector2.zero, default, default); r.anchorMax = Vector2.one; if (gelap > 0) r.gameObject.AddComponent<Image>().color = new Color(.04f, .04f, .06f, gelap); return r.gameObject; }
        Image Gambar(string f, Transform i, Vector2 j, Vector2 p, Vector2 u) { var g = Kotak(f, i, j, p, u).gameObject.AddComponent<Image>(); g.sprite = Muat<Sprite>(G + f + ".png"); g.raycastTarget = false; return g; }
        Text Tulis(string n, Transform i, Vector2 j, Vector2 p, Vector2 u, int uk, string isi, TextAnchor rata = TextAnchor.MiddleCenter) { var t = Kotak(n, i, j, p, u).gameObject.AddComponent<Text>(); t.font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf"); t.fontSize = uk; t.text = isi; t.alignment = rata; t.color = Color.white; t.raycastTarget = false; t.fontStyle = FontStyle.Bold; return t; }
        var tengah = Vector2.one / 2; Button pertama = null;
        void Pilihan(Image g, string pilih, Button b) { UnityEventTools.AddStringPersistentListener(b.onClick, suara.Antarmuka, "tekan"); var e = new EventTrigger.Entry { eventID = EventTriggerType.PointerEnter }; UnityEventTools.AddStringPersistentListener(e.callback, suara.Antarmuka, "sorot"); b.gameObject.AddComponent<EventTrigger>().triggers.Add(e); g.raycastTarget = true; b.targetGraphic = g; b.transition = Selectable.Transition.SpriteSwap; var x = Muat<Sprite>(G + pilih + ".png"); b.spriteState = new SpriteState { highlightedSprite = x, selectedSprite = x, pressedSprite = x }; }
        void Tombol(Transform i, string isi, float y, UnityEngine.Events.UnityAction aksi) { var g = Gambar("tombol", i, tengah, new Vector2(0, y), new Vector2(360, 82)); var b = g.gameObject.AddComponent<Button>(); Pilihan(g, "tombol_pilih", b); UnityEventTools.AddPersistentListener(b.onClick, aksi); Tulis("isi", g.transform, tengah, new Vector2(0, 4), new Vector2(340, 76), 32, isi); pertama ??= b; }
        void Judul(string f, Transform i, Vector2 p, float tinggi, float miring) { var g = Gambar(f, i, tengah, p, new Vector2(900, tinggi)); g.preserveAspect = true; g.transform.localRotation = Quaternion.Euler(0, 0, miring); }
        // Semua panel dan tombol memakai potongan miring hitam-merah yang sama (Alat/gambar.py)
        Image Panel(string n, Transform induk, Vector2 jangkar, Vector2 pos, Vector2 uk, float miring) { var i = Kotak(n, induk, jangkar, pos, uk).gameObject.AddComponent<Image>(); i.sprite = Muat<Sprite>(G + "persona.png"); i.type = Image.Type.Sliced; i.pixelsPerUnitMultiplier = 3; i.raycastTarget = false; i.transform.localRotation = Quaternion.Euler(0, 0, miring); return i; }
        (Text, CanvasGroup) Pil(string n, Transform induk, Vector2 jangkar, Vector2 pos, int uk, float miring = 0, string isi = "") {
            var r = Panel(n, induk, jangkar, pos, new Vector2(100, 40), miring).transform;
            var l = r.gameObject.AddComponent<HorizontalLayoutGroup>(); l.padding = new RectOffset(24, 24, 6, 9); l.childAlignment = TextAnchor.MiddleCenter; l.childForceExpandWidth = l.childForceExpandHeight = false; l.childControlWidth = l.childControlHeight = true; var c = r.gameObject.AddComponent<ContentSizeFitter>(); c.horizontalFit = c.verticalFit = ContentSizeFitter.FitMode.PreferredSize;
            var t = Tulis("teks", r, tengah, default, default, uk, isi); t.horizontalOverflow = HorizontalWrapMode.Overflow; t.verticalOverflow = VerticalWrapMode.Overflow; return (t, r.gameObject.AddComponent<CanvasGroup>());
        }
        string K(string tombol, string guna) => $"<color=#{Permainan.Merah}>{tombol}</color> {guna}";
        var bawah = new Vector2(.5f, 0);
        var kontrol = string.Join("     ", K("WASD", "jalan"), K("Mouse", "lihat"), K("Shift", "lari"), K("Spasi", "lompat"), K("Ctrl", "mengendap")) + "\n" + string.Join("     ", K("E", "periksa"), K("F", "pasang umpan"), K("H", "petunjuk arah"), K("V", "sudut pandang"), K("Esc", "jeda"));
        var m = I.panelMenu = Layar("Menu", .45f); Gambar("judul", m.transform, tengah, new Vector2(0, 235), new Vector2(900, 420)); Tombol(m.transform, "Mulai mencari", -70, I.Mulai); Tombol(m.transform, "Keluar", -165, I.Keluar); Pil("kontrol", m.transform, bawah, new Vector2(0, 40), 22, 0, kontrol);
        // HUD
        var h = I.panelHud = Layar("HUD", 0); (I.teksTujuan, I.grupTujuan) = Pil("tujuan", h.transform, new Vector2(0, 1), new Vector2(24, -30), 23, 1.5f);
        var pu = Panel("uang", h.transform, Vector2.one, new Vector2(-24, -24), new Vector2(172, 46), -1.5f).transform; Gambar("i_koin", pu, new Vector2(0, .5f), new Vector2(22, 3), new Vector2(32, 32)); I.teksUang = Tulis("jumlah", pu, new Vector2(1, .5f), new Vector2(-22, 3), new Vector2(92, 34), 22, "", TextAnchor.MiddleRight);
        var ph = Panel("percaya", h.transform, Vector2.one, new Vector2(-24, -76), new Vector2(150, 46), -1.5f).transform; I.ikonHati = Enumerable.Range(0, 3).Select(i => Gambar("hati", Gambar("hati_kosong", ph, tengah, new Vector2((i - 1) * 36, 3), new Vector2(30, 30)).transform, tengah, default, new Vector2(30, 30))).ToArray();
        var pb = Kotak("tas", h.transform, Vector2.zero, new Vector2(24, 20), new Vector2(230, 74)); I.grupTas = pb.gameObject.AddComponent<CanvasGroup>(); I.grupTas.alpha = 0; I.ikonUmpan = Enumerable.Range(0, 3).Select(i => Gambar("i_ikan", Gambar("slot", pb, new Vector2(0, .5f), new Vector2(i * 76, 0), new Vector2(72, 72)).transform, tengah, new Vector2(1, 4), new Vector2(48, 48))).ToArray(); foreach (var q in I.ikonUmpan) q.enabled = false;
        (I.teksAjakan, I.grupAjakan) = Pil("ajakan", h.transform, bawah, new Vector2(0, 112), 23); (I.teksCatatan, I.grupCatatan) = Pil("catatan", h.transform, bawah, new Vector2(0, 40), 22, .8f); I.panelCatatan = I.grupCatatan.gameObject;
        (_, I.grupBantuan) = Pil("bantuan", h.transform, new Vector2(1, 0), new Vector2(-24, 18), 18, 0, string.Join("     ", K("H", "petunjuk arah"), K("V", "sudut pandang"), K("Esc", "jeda")));
        var tk = I.panelToko = Layar("Toko", .6f); tk.transform.SetParent(h.transform, false);
        for (var i = 0; i < 3; i++) {
            var q = Gambar("kartu", tk.transform, tengah, new Vector2((i - 1) * 310, 10), new Vector2(280, 340)); q.transform.localRotation = Quaternion.Euler(0, 0, new[] { 2.5f, -1.5f, 2 }[i]); var b = q.gameObject.AddComponent<Button>(); Pilihan(q, "kartu_pilih", b); UnityEventTools.AddIntPersistentListener(b.onClick, I.Beli, i);
            Gambar(new[] { "i_ikan", "i_susu", "i_onigiri" }[i], q.transform, tengah, new Vector2(0, 50), new Vector2(200, 200)); Tulis("nama", q.transform, bawah, new Vector2(0, 32), new Vector2(250, 76), 27, new[] { "Ikan", "Susu", "Onigiri" }[i] + "\n¥" + I.harga);
        }
        Judul("judul_toko", tk.transform, new Vector2(0, 325), 120, 2); (I.teksToko, _) = Pil("pesan toko", tk.transform, tengah, new Vector2(0, 228), 24);
        Tombol(tk.transform, "Tidak jadi", -240, I.TutupToko); tk.SetActive(false); pertama = null;
        var j = I.panelJeda = Layar("Jeda", .6f); Judul("judul_jeda", j.transform, new Vector2(0, 260), 150, 2); Tombol(j.transform, "Lanjut", 100, I.Lanjut); Tombol(j.transform, "Restart", 5, I.Ulang); Tombol(j.transform, "Keluar", -90, I.Keluar); Pil("kontrol", j.transform, bawah, new Vector2(0, 40), 18, 0, kontrol);
        // Tinggi panel petunjuk mengikuti isinya
        var bk = Gambar("buku", j.transform, new Vector2(0, 1), new Vector2(64, -330), new Vector2(400, 0)); bk.type = Image.Type.Sliced; bk.transform.localRotation = Quaternion.Euler(0, 0, 1); var bl = bk.gameObject.AddComponent<VerticalLayoutGroup>(); bl.padding = new RectOffset(34, 34, 40, 34); bl.childForceExpandHeight = false; bl.childControlWidth = bl.childControlHeight = true; bk.gameObject.AddComponent<ContentSizeFitter>().verticalFit = ContentSizeFitter.FitMode.PreferredSize;
        I.teksBuku = Tulis("isi", bk.transform, tengah, default, default, 18, "", TextAnchor.UpperLeft); I.teksBuku.lineSpacing = 1.1f; var bj = Gambar("judul_buku", bk.transform, new Vector2(0, 1), new Vector2(26, 24), new Vector2(200, 50)); bj.preserveAspect = true; bj.gameObject.AddComponent<LayoutElement>().ignoreLayout = true;
        var w = I.panelMenang = Layar("Menang", .3f); var kiri = Kotak("kiri", w.transform, tengah, new Vector2(-520, 0), default);   // di samping, supaya kucing di kepala tetap kelihatan
        Gambar("balon_ketemu", kiri, tengah, new Vector2(0, 245), new Vector2(560, 420)); Pil("isi", kiri, tengah, new Vector2(0, -10), 32, 1, "Dia percaya padamu! Ayo pulang."); Tombol(kiri, "Main lagi", -110, I.Ulang); Tombol(kiri, "Keluar", -205, I.Keluar);
        foreach (var x in new[] { h, j, w }) x.SetActive(false);
    }
}
