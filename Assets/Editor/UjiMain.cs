using System.Collections; using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine; using UnityEngine.InputSystem; using UnityEngine.InputSystem.LowLevel;
/// Main otomatis dari menu sampai menang, dengan tombol keyboard tiruan. Alat/unity.sh UjiMain.Jalan
public static class UjiMain {
    static IEnumerator alur; static float tunggu; static int gagal; static Keyboard kb;
    public static void Jalan() {
        EditorSceneManager.OpenScene("Assets/Adegan/Main.unity"); EditorSettings.enterPlayModeOptionsEnabled = true; EditorSettings.enterPlayModeOptions = EnterPlayModeOptions.DisableDomainReload; Application.runInBackground = true;
        InputSystem.settings.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView; InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
        Application.logMessageReceived += (a, b, t) => { if (t is LogType.Exception or LogType.Error && !a.StartsWith("GAGAL")) { gagal++; Debug.Log("GAGAL error saat main: " + a); } };
        alur = Alur(); EditorApplication.update += () => { EditorApplication.QueuePlayerLoopUpdate(); if (!Application.isPlaying) return; Pantau(); if (Time.unscaledTime < tunggu) return; try { if (!alur.MoveNext()) Selesai(); else if (alur.Current is float f) tunggu = Time.unscaledTime + f; } catch (System.Exception e) { Debug.Log("GAGAL " + e); gagal++; Selesai(); } };
        EditorApplication.EnterPlaymode();
    }
    static void Selesai() { Debug.Log("UKUR hasil uji: " + (gagal == 0 ? "LULUS" : gagal + " GAGAL")); EditorApplication.Exit(gagal == 0 ? 0 : 4); }
    // Pantau tiap frame: jarak kaki dari titik pemain, dan perpindahan pinggul per 0,1 detik
    static float kakiJauh, langkah, waktuLalu; static Vector3? pinggulLalu;
    static void Pantau() {
        var p = Permainan.I ? Permainan.I.pemain : null; if (!p) return; var t = p.anim.GetComponentsInChildren<Transform>(); Vector3 B(string n) => Vector3.ProjectOnPlane(t.First(x => x.name.EndsWith(n)).position - p.transform.position, Vector3.up);
        kakiJauh = Mathf.Max(kakiJauh, ((B("LeftFoot") + B("RightFoot")) / 2).magnitude); if (Time.time - waktuLalu < .1f) return; var h = B("Hips"); if (pinggulLalu is Vector3 l) langkah = Mathf.Max(langkah, (h - l).magnitude); pinggulLalu = h; waktuLalu = Time.time;
    }
    static void Cek(bool ok, string apa) { if (!ok) gagal++; Debug.Log((ok ? "UKUR ok " : "GAGAL ") + apa); }
    static void Tekan(params Key[] k) => InputSystem.QueueStateEvent(kb, new KeyboardState(k));
    static void Pindah(Pemain p, Vector3 ke, Vector3 lihat) { var c = p.GetComponent<CharacterController>(); c.enabled = false; p.transform.position = ke; c.enabled = true; p.Hadap(lihat); }
    static void Foto(string n) {
        var c = Camera.main; var k = Object.FindAnyObjectByType<Canvas>(); k.renderMode = RenderMode.ScreenSpaceCamera; k.worldCamera = c; k.planeDistance = .3f; var rt = RenderTexture.GetTemporary(1600, 900, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); c.targetTexture = rt; Canvas.ForceUpdateCanvases(); c.Render();
        RenderTexture.active = rt; var x = new Texture2D(1600, 900, TextureFormat.RGB24, false); x.ReadPixels(new Rect(0, 0, 1600, 900), 0, 0); File.WriteAllBytes($"Logs/main_{n}.jpg", x.EncodeToJPG(90)); Object.Destroy(x); c.targetTexture = null; RenderTexture.active = null; k.renderMode = RenderMode.ScreenSpaceOverlay; RenderTexture.ReleaseTemporary(rt);
    }
    /// Titik terendah kulit kucing (tanpa ekor) terhadap tanah di bawahnya.
    static void Menapak(Kucing k) {
        var r = (SkinnedMeshRenderer)k.kulit; var m = new Mesh(); r.BakeMesh(m, true); var v = m.vertices.Select(x => r.transform.TransformPoint(x)).Where(x => Vector3.Dot(x - k.transform.position, k.transform.forward) > -.25f).OrderBy(x => x.y).First(); Object.Destroy(m);
        var tinggi = Enumerable.Range(0, 8).Select(i => Physics.Raycast(k.transform.position + Quaternion.Euler(0, i * 45, 0) * Vector3.forward * .3f + Vector3.up * .4f, Vector3.down, out var h, 1, ~(1 << k.gameObject.layer | 1 << 2)) ? h.point.y : 0).ToArray(); var tepi = tinggi.Max() - tinggi.Min() > .05f;   // badannya melintang di bibir trotoar 13 cm
        var ada = Physics.Raycast(v + Vector3.up * .3f, Vector3.down, out var t, 1, ~(1 << k.gameObject.layer | 1 << 2)); var melayang = k.anim.GetCurrentAnimatorStateInfo(0).IsName("Lari") && v.y > t.point.y && v.y - t.point.y < .17f;   // lari: semua kaki boleh di udara, setinggi trotoar saat turun
        Cek(ada && (melayang || Mathf.Abs(v.y - t.point.y) < (tepi ? .1f : .03f)), $"kucing menapak saat {k.keadaan}: {v.y - t.point.y:0.000} m di atas {(tepi ? "tepi trotoar " : "")}{(ada ? t.collider.name : "?")}");
    }
    static void Dekat(Kucing k, string n) { var c = Camera.main; var (p, r, f) = (c.transform.position, c.transform.rotation, c.fieldOfView); var t = k.transform; c.fieldOfView = 35; c.transform.position = t.position + t.forward * 1.1f + t.right * 1.3f + Vector3.up * .75f; c.transform.LookAt(t.position + Vector3.up * .2f); Foto(n); c.transform.SetPositionAndRotation(p, r); c.fieldOfView = f; }
    static IEnumerator Alur() {
        yield return 1f; kb = Keyboard.current ?? InputSystem.AddDevice<Keyboard>(); if (Mouse.current == null) InputSystem.AddDevice<Mouse>(); var I = Permainan.I; var p = I.pemain; var k = I.kucing;
        Cek(I.panelMenu.activeSelf, "menu tampil"); var awalJauh = Vector3.Distance(I.kucing.transform.position, I.pemain.transform.position); Cek(awalJauh > 10, $"kucing mulai jauh dari pemain: {awalJauh:0.0} m"); Foto("01_menu");
#if !ENABLE_INPUT_SYSTEM
        Cek(false, "Input System mati di Player Settings: exe tidak akan membaca mouse dan keyboard");
#endif
        yield return .3f; Vector2 tb = I.panelMenu.GetComponentInChildren<UnityEngine.UI.Button>().transform.position; InputSystem.QueueStateEvent(Mouse.current, new MouseState { position = tb }); yield return .2f; InputSystem.QueueStateEvent(Mouse.current, new MouseState { position = tb }.WithButton(MouseButton.Left)); yield return .2f; InputSystem.QueueStateEvent(Mouse.current, new MouseState { position = tb }); yield return .6f; Cek(I.panelHud.activeSelf && !I.panelMenu.activeSelf, "masuk permainan"); Foto("02_mulai");
        if (System.Environment.GetEnvironmentVariable("BAGIAN") == "kucing") {   // kaburkan dia berkali-kali: tempatnya harus menyebar dan selalu tercapai
            var ganti = typeof(Kucing).GetMethod("Ganti", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance); var titik = new System.Collections.Generic.List<Vector3>(); Time.timeScale = 6; Pindah(p, new Vector3(5, .1f, 0), Vector3.zero);
            var lewat = 0; for (var n = 0; n < 24; n++) {
                ganti.Invoke(k, new object[] { n % 3 == 2 ? Kucing.Keadaan.Pergi : Kucing.Keadaan.Kabur }); var arah = Vector3.zero; var awal = k.transform.position; var lama0 = Time.time; var dekat = 99f;
                while (k.keadaan != Kucing.Keadaan.Tidur && Time.time - lama0 < 70) { yield return 0f; if (arah == Vector3.zero && Vector3.Distance(awal, k.transform.position) > 2) arah = k.transform.position - awal; dekat = Mathf.Min(dekat, Vector3.Distance(k.transform.position, p.transform.position)); } if (dekat < 2) lewat++;
                var q = k.transform.position; Cek(k.keadaan == Kucing.Keadaan.Tidur, $"pindah {n} {(n % 3 == 2 ? "pergi" : "kabur")} ke x {q.x:0.0} z {q.z:0.0} {k.NamaTempat}, {Time.time - lama0:0} detik, awalnya ke {(arah.x < 0 ? "kiri" : "kanan")} tujuannya {(q.x < awal.x ? "kiri" : "kanan")}, terdekat ke pemain {dekat:0.0}"); titik.Add(q);
                if (n % 4 == 3) Pindah(p, new Vector3(Random.Range(-24f, 16f), .1f, 0), Vector3.zero);
            }
            var beda = titik.Select(q => (Mathf.RoundToInt(q.x / 3), q.z > 0)).Distinct().Count(); Cek(beda >= 12, $"tempat berbeda {beda} dari 24, x {titik.Min(q => q.x):0} sampai {titik.Max(q => q.x):0}, utara {titik.Count(q => q.z > 0)}"); Cek(lewat <= 1, $"lewat kaki pemain {lewat} kali"); Time.timeScale = 1; yield break;
        }
        if (System.Environment.GetEnvironmentVariable("BAGIAN") == "lompat") {   // hanya deretan foto lompat dari samping, 60 bingkai per detik
            Time.captureDeltaTime = 1 / 60f; var c = Camera.main; I.panelHud.SetActive(false); for (var n = 0; n < 4; n++) { var lari = n > 1;
                Pindah(p, new Vector3(10, .1f, 0), Vector3.zero); if (lari) Tekan(Key.W, Key.LeftShift); for (var t = 0; t < 50; t++) yield return 0f; if (lari) Tekan(Key.W, Key.LeftShift, Key.Space); else Tekan(Key.Space);
                for (var t = 0; t < 60; t++) { yield return 0f; if (t % 4 == 0) { var (q, r) = (c.transform.position, c.transform.rotation); var x = p.transform.position; x.y = .75f; c.transform.position = x + p.transform.right * 3f + p.transform.forward * 1.1f; c.transform.LookAt(x); Foto($"l{n}_{t / 4}"); c.transform.SetPositionAndRotation(q, r); } if (t == 45) Tekan(); }
            }
            Time.captureDeltaTime = 0; yield break;
        }
        int Langkah() => Suara.I.jumlah.Where(x => x.Key.StartsWith("langkah")).Sum(x => x.Value); var l0 = Langkah(); yield return .5f; Cek(Langkah() == l0, "diam: tidak ada bunyi langkah"); var a = p.transform.position; Tekan(Key.W); yield return 1.5f; Cek(Langkah() - l0 is >= 3 and <= 8, $"bunyi langkah {Langkah() - l0} kali dalam 1,5 detik"); Foto("03_jalan"); Tekan(); var d = Vector3.Distance(a, p.transform.position); Cek(d is > 1.8f and < 3.4f, $"jalan 1,5 detik = {d:0.00} m, laju {p.Laju:0.0}, fps {Time.frameCount / Time.time:0}"); Cek(Vector3.ProjectOnPlane(p.kepala.position - p.transform.position, Vector3.up).magnitude < .35f, "badan tidak lepas dari titik pemain");
        Tekan(Key.V); yield return .3f; Cek(p.OrangPertama, "pandangan orang pertama"); Tekan(); Foto("04_orang_pertama"); Tekan(Key.V); yield return .2f; Tekan(); yield return .1f; Cek(!p.OrangPertama, "kembali ke orang ketiga");
        Tekan(Key.Escape); yield return .2f; Cek(I.panelJeda.activeSelf && Time.timeScale == 0, "jeda"); Foto("05_jeda"); Tekan(); yield return .1f; I.Lanjut(); yield return .2f;
        if (System.Environment.GetEnvironmentVariable("BAGIAN") != "kucing") {   // BAGIAN=kucing: lewati petunjuk, kardus, trotoar
        for (var i = 0; i < I.petunjuk.Length; i++) {
            var q = I.petunjuk[i]; var ke = q.transform.position; k.enabled = false; var sisi = ke.z < 0 ? .75f : -.75f; Pindah(p, ke + new Vector3(.2f, .05f, sisi), ke); yield return .6f; kakiJauh = langkah = 0; pinggulLalu = null; Cek(I.teksAjakan.text.Contains(q.nama), $"ajakan {q.nama}: {I.teksAjakan.text}");
            Tekan(Key.E); yield return .1f; Tekan(); yield return .9f; Cek(I.panelCatatan.activeSelf && !I.teksCatatan.text.Contains("{"), $"catatan {q.nama}: {I.teksCatatan.text}"); Foto($"07_petunjuk{i + 1}"); yield return 2.4f; Cek(kakiJauh < .12f && langkah < .16f, $"tidak melompat saat {q.gerak}: kaki {kakiJauh:0.00} m, badan {langkah:0.00} m per 0,1 detik"); yield return .5f; Cek(q.sudah && !I.teksAjakan.text.Contains(q.nama), $"{q.nama} tidak bisa diperiksa lagi"); if (i == 4) { Foto("07_papan"); }
        }
        k.enabled = true;
        foreach (var (kd, awal) in Object.FindObjectsByType<Rigidbody>(FindObjectsInactive.Exclude).Where(x => x.name == "kardus" && x.position.y < .5f).Select(x => (x.transform, x.position)).ToArray()) {
            if (Vector3.Distance(kd.position, awal) > .15f) continue; var ks = kd.position; var jauh = 0f;   // dari jalan, lalu dari kiri dan kanan: satu sisi boleh mentok tembok atau tumpukan
            foreach (var sisi in new[] { new Vector3(0, .1f, -1.1f * Mathf.Sign(ks.z)), new Vector3(1.1f, .1f, 0), new Vector3(-1.1f, .1f, 0) }) { if (jauh > .15f) break; var k0 = kd.position; var semua = Object.FindObjectsByType<Rigidbody>(FindObjectsInactive.Exclude).Where(x => x.name == "kardus" && Vector3.Distance(x.position, k0) < 1).Select(x => (x, x.position)).ToArray(); Pindah(p, k0 + sisi, k0); yield return .2f; Tekan(Key.W); yield return .9f; Foto("07_dorong"); Tekan(); jauh = semua.Max(x => Vector3.Distance(x.position, x.x.position)); yield return .1f; }
            Cek(jauh > .15f, $"kardus di {ks} terdorong {jauh:0.00} m");
        }
        foreach (var arah2 in new[] { 1f, -1f }) { var dari = new Vector3(1.5f, .1f, arah2 * 1.6f); Pindah(p, dari, dari + Vector3.forward * arah2); yield return .2f; Tekan(Key.W); yield return 1.3f; Foto("07_trotoar" + arah2); Tekan(); Cek(Mathf.Abs(p.transform.position.z) > 3.2f && p.transform.position.y > .08f, $"naik trotoar sisi {arah2}: {p.transform.position}"); yield return .1f; }
        }
        // lari: animasi Running
        Pindah(p, new Vector3(8, .1f, 0), Vector3.zero); yield return .2f; kakiJauh = 0; Tekan(Key.W, Key.LeftShift); yield return .9f; Cek(p.Laju > 4 && p.anim.GetCurrentAnimatorStateInfo(0).IsName("Running"), $"lari {p.Laju:0.0} m/detik memakai animasi Running, kaki {kakiJauh:0.00}"); Foto("08_lari"); Tekan(); yield return .3f;
        // lompat: diam dan sambil lari
        var lutut = new[] { "LeftLeg", "RightLeg" }.Select(n => p.anim.GetComponentsInChildren<Transform>().First(x => x.name.EndsWith(n))).ToArray(); var duluan = 0f;
        foreach (var tuts in new[] { new[] { Key.Space }, new[] { Key.W, Key.LeftShift, Key.Space } }) {
            Pindah(p, new Vector3(8, .1f, 0), Vector3.zero); if (tuts.Length > 1) Tekan(Key.W, Key.LeftShift); yield return .5f; var dasar = p.transform.position.y; var puncak = 0f; var (awal, balas) = (0f, 0f); Tekan(tuts); yield return .02f;
            for (var t = 0; t < 25; t++) { puncak = Mathf.Max(puncak, p.transform.position.y - dasar); if (p.transform.position.y - dasar > .12f) { var s = Vector3.Dot(lutut[0].position - lutut[1].position, p.transform.forward); if (awal == 0 && Mathf.Abs(s) > .06f) awal = s; balas = Mathf.Max(balas, -s * Mathf.Sign(awal)); } if (t == 14) { Foto(tuts.Length > 1 ? "09_lompat_lari" : "09_lompat"); Cek(p.Melompat, "masih di udara"); } yield return .02f; } yield return .6f;
            Cek(awal != 0 && balas > .06f, $"kaki bertukar di udara: awal {awal:0.00}, lalu {balas:0.00} m"); Cek(awal * duluan <= 0, "lompatan berikutnya dimulai kaki sebelahnya"); duluan = awal;
            Cek(puncak is > .45f and < .75f, $"lompat setinggi {puncak:0.00} m"); Cek(!p.Melompat && Mathf.Abs(p.transform.position.y - dasar) < .05f, "mendarat lagi, Spasi yang ditahan tidak melompat terus"); Tekan(); yield return .3f;
        }
        // koin
        for (var i = 0; i < I.koin.Length; i++) { var u = I.uang; var q = I.koin[i].position; var ada = I.koin[i].gameObject.activeSelf; Pindah(p, q + new Vector3(.4f, -.35f, 0), q); yield return .15f; Cek(!ada || I.uang == u + 100, $"koin {i} di {q}"); if (i == 0) Foto("08_koin"); Cek(UnityEngine.AI.NavMesh.SamplePosition(q, out var nh, .8f, -1), $"koin {i} terjangkau"); }
        // toko dari luar, zebra cross
        Pindah(p, I.toko.position + new Vector3(0, .05f, 4.6f), I.toko.position); yield return .5f; Foto("20_toko"); Pindah(p, I.toko.position + new Vector3(1.6f, .05f, .3f), I.toko.position + new Vector3(1.6f, 0, -3)); yield return .5f; Foto("21_toko_dekat"); Pindah(p, new Vector3(-15, .1f, 3.5f), new Vector3(-15, 0, -3)); yield return .5f; Foto("22_zebra"); Tekan(Key.Escape); yield return .2f; Foto("24_buku"); Tekan(); yield return .1f; I.Lanjut(); yield return .2f; Pindah(p, I.toko.position + new Vector3(-8, .05f, -.6f), I.toko.position + new Vector3(-8, 0, 5)); yield return 1f; Foto("23_mepet");
        // petunjuk arah, hanya sebentar
        Cek(I.jejak.tujuan == null, "panah mati sebelum H"); Tekan(Key.H); yield return .2f; Tekan(); Cek(I.jejak.tujuan == I.toko, "H menunjuk ke toko"); var nyala = Time.time; while (I.jejak.tujuan != null && Time.time - nyala < 8) yield return .05f; Cek(Time.time - nyala is > 4 and < 5.6f, $"panah mati lagi setelah {Time.time - nyala:0.0} detik");
        // salah umpan, lalu kaget, lalu tiga kali benar
        for (var ronde = 0; ronde < 5; ronde++) {
            while (I.sajian.Count > 0 && k.keadaan != Kucing.Keadaan.Mendekat) I.Habis(I.sajian[0]);   // sisa umpan ronde lalu
            for (var t = 0; t < 250 && k.keadaan != Kucing.Keadaan.Tidur; t++) yield return .2f; Cek(k.keadaan == Kucing.Keadaan.Tidur, $"ronde {ronde}: kucing tidur {k.NamaTempat}"); if (ronde == 0) { yield return .6f; Dekat(k, "k_tidur"); Menapak(k); }
            Pindah(p, I.toko.position + Vector3.up * .05f, I.toko.position + Vector3.back); if (ronde == 0) Tekan(Key.W); yield return .4f; Cek(I.teksAjakan.text.Contains("Lawson"), "ajakan toko: " + I.teksAjakan.text); if (ronde == 0) { Cek(p.anim.GetCurrentAnimatorStateInfo(0).IsName("Walking"), "berjalan ke toko"); Tekan(Key.W, Key.E); } else Tekan(Key.E); yield return .2f; if (ronde == 0) { Tekan(Key.W); yield return .6f; Cek(p.Laju == 0 && p.anim.GetCurrentAnimatorStateInfo(0).IsName("Look_Around") && !p.anim.IsInTransition(0), "kaki berhenti saat belanja walau W ditahan"); } Tekan(); Cek(I.panelToko.activeSelf && !p.BisaGerak, "toko terbuka"); if (ronde == 0) { Foto("09_toko"); yield return .2f; }
            var beli = ronde == 0 ? ((int)I.suka + 1) % 3 : (int)I.suka; var uang = I.uang; Vector2 kartu = I.panelToko.GetComponentsInChildren<UnityEngine.UI.Button>()[beli].transform.position; InputSystem.QueueStateEvent(Mouse.current, new MouseState { position = kartu }); yield return .1f; InputSystem.QueueStateEvent(Mouse.current, new MouseState { position = kartu }.WithButton(MouseButton.Left)); yield return .1f; InputSystem.QueueStateEvent(Mouse.current, new MouseState { position = kartu }); yield return .2f;
            Cek(I.uang == uang - 100 && I.tas.Count == 1 && (int)I.tas[0] == beli && p.BisaGerak, $"beli {beli}, sisa ¥{I.uang}"); Cek(I.teksAjakan.text.Contains("[E]") && I.teksAjakan.text.Contains("[F]"), "di depan toko dengan umpan: dua ajakan"); if (ronde == 0) Foto("09_dua_ajakan");
            if (ronde == 2) {   // dua umpan sekaligus, satu jauh dari kucing
                Tekan(Key.F); yield return .1f; Tekan(); yield return .3f; Cek(I.sajian.Count == 1 && I.tas.Count == 0, "umpan pertama"); Cek(k.incaran != null == k.Mencium(I.sajian[0]) || k.keadaan != Kucing.Keadaan.Tidur, "kucing hanya datang kalau tercium"); yield return 1.4f;
                if (k.keadaan == Kucing.Keadaan.Tidur) { I.tas.Add(I.suka); } else { I.Habis(I.sajian[0]); I.tas.Add(I.suka); for (var t = 0; t < 250 && k.keadaan != Kucing.Keadaan.Tidur; t++) yield return .2f; }
            }
            var kp = k.transform.position; var arah = (new Vector3(kp.x > 0 ? kp.x - 5 : kp.x + 5, .1f, kp.z * .6f)); Pindah(p, arah, kp); yield return .3f; var ada = I.sajian.Count; Cek(I.teksAjakan.text.Contains("[F]"), "ajakan pasang: " + I.teksAjakan.text); Tekan(Key.F); yield return .1f; Tekan(); yield return .2f; Cek(I.sajian.Count == ada + 1, $"umpan terpasang, di jalan ada {I.sajian.Count}"); Cek(I.teksAjakan.text == "", "ajakan hilang selama gerakan"); Foto("10_umpan" + ronde);
            for (var t = 0; t < 10 && k.keadaan == Kucing.Keadaan.Tidur; t++) yield return .1f; Cek(k.keadaan == Kucing.Keadaan.Mendekat && I.teksCatatan.text.Contains("mencium"), $"langsung mendekat: {k.keadaan}"); var um = k.incaran.g.transform.position; var dulu = k.transform.position; yield return 1f; Cek(Vector3.Distance(dulu, k.transform.position) > .4f || k.Ragu, $"sudah bergerak {Vector3.Distance(dulu, k.transform.position):0.00} m dalam 1 detik");
            if (ronde == 3) { for (var t = 0; t < 40 && !k.Ragu; t++) yield return .2f; Cek(k.Ragu && k.keadaan == Kucing.Keadaan.Mendekat, "ragu karena pemain di dekat umpan, tidak kabur"); yield return .5f; Dekat(k, "k_ragu"); }
            var jauh = um + (um - kp).normalized * 4.2f; jauh.y = .1f; jauh.z = Mathf.Clamp(jauh.z, -3.5f, 3.5f); Pindah(p, jauh, um);
            for (var t = 0; t < 80 && k.keadaan == Kucing.Keadaan.Mendekat; t++) { if (t == 4) { Foto("11_mendekat" + ronde); Dekat(k, "k_jalan" + ronde); Menapak(k); } yield return .2f; }
            if (ronde == 0) { Cek(k.keadaan == Kucing.Keadaan.Pergi && I.hati == 0 && I.sajian.Count == 0, "salah umpan: melengos"); continue; }
            Cek(k.keadaan == Kucing.Keadaan.Makan, $"makan ({k.keadaan})"); yield return .1f; Cek(k.anim.GetCurrentAnimatorStateInfo(0).IsName("Makan") || k.anim.GetNextAnimatorStateInfo(0).IsName("Makan"), "animasi makan"); yield return .5f; Foto("12_makan" + ronde); Dekat(k, "k_makan" + ronde); Menapak(k);
            if (ronde == 1) { Tekan(Key.W, Key.LeftShift); yield return .7f; Tekan(); Cek(k.keadaan == Kucing.Keadaan.Kabur && I.hati == 0, "lari saat dia makan: kabur"); Foto("13_kabur"); Dekat(k, "k_kabur"); Cek(k.anim.GetCurrentAnimatorStateInfo(0).IsName("Lari"), "animasi lari kucing"); yield return .2f;
                I.tas.Add(I.suka); Tekan(Key.F); yield return .1f; Tekan(); yield return .2f; Cek(I.sajian.Count == 1 && I.teksCatatan.text.Contains("masih kabur"), "umpan saat kabur: " + I.teksCatatan.text); I.Habis(I.sajian[0]); continue; }
            yield return 5f; Cek(I.hati == ronde - 1, $"hati {I.hati}");
        }
        p.GantiPandangan(); for (var t = 0; t < 60 && k.keadaan != Kucing.Keadaan.Jinak; t++) yield return .2f; Cek(k.keadaan == Kucing.Keadaan.Jinak, "kucing datang sendiri");
        yield return .55f; Foto("14_lompat"); yield return .9f; Cek(Vector3.Distance(k.transform.position, p.kepala.position) < .4f, "kucing duduk di kepala"); Cek(!p.OrangPertama, "menang dari orang pertama: kamera kembali ke belakang"); Foto("15_di_kepala"); Dekat(k, "k_kepala"); yield return 2f; Cek(I.panelMenang.activeSelf, "layar menang"); Foto("16_menang"); var bisu = Suara.I.klip.Select(x => x.name).Where(x => x != "suasana" && !Suara.I.jumlah.ContainsKey(x)).ToArray(); Cek(bisu.Length == 0, $"semua {Suara.I.klip.Length} suara pernah diputar, belum: {string.Join(", ", bisu)}"); Cek(Suara.I.GetComponents<AudioSource>().Any(x => x.loop && x.isPlaying), "suasana jalan berputar"); var tk = Suara.I.jumlah["tekan"]; var lama = I; I.panelMenang.GetComponentInChildren<UnityEngine.UI.Button>().onClick.Invoke(); Cek(Suara.I.jumlah["tekan"] == tk + 1, "tombol Main lagi berbunyi"); yield return 1.5f; Cek(Permainan.I != lama && Permainan.I.panelMenu.activeSelf, "Main lagi memuat ulang dari menu"); yield return .1f;
    }
}
