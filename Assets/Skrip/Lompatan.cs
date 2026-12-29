using System.Linq; using UnityEngine;
/// Kaki bergantian: satu lutut naik duluan, bertukar di puncak, dan lompatan berikutnya dimulai kaki sebelahnya.
/// Pose lompat yang ditumpuk di atas animasi diam: ancang-ancang, meregang, menekuk di puncak, menjangkau, mendarat. Tiap pose didekati halus, tidak pernah meloncat.
public class Lompatan {
    // Derajat. paha: ke depan, lutut: menekuk, ujung: jinjit, badan: membungkuk, lengan: terayun ke depan-atas, buka: ke samping, siku: menekuk, tinggi: regang badan
    struct Pose { public float pahaKi, pahaKa, lututKi, lututKa, ujung, badan, lenganKi, lenganKa, buka, siku, tinggi; }
    static readonly Pose Diam = new() { tinggi = 1 };
    static readonly Pose Ancang = new() { pahaKi = 58, pahaKa = 58, lututKi = 104, lututKa = 104, badan = 30, lenganKi = -55, lenganKa = -55, buka = 14, siku = 12, tinggi = .93f };
    static readonly Pose Regang = new() { pahaKi = 64, pahaKa = -16, lututKi = 78, lututKa = 8, ujung = 40, badan = -6, lenganKi = -30, lenganKa = 146, buka = 20, siku = 20, tinggi = 1.09f };
    static readonly Pose Puncak = new() { pahaKi = 88, pahaKa = -10, lututKi = 100, lututKa = 34, ujung = 26, badan = 8, lenganKi = -24, lenganKa = 118, buka = 34, siku = 34, tinggi = 1 };
    static readonly Pose Jangkau = new() { pahaKi = -14, pahaKa = 66, lututKi = 52, lututKa = 62, ujung = 14, badan = 6, lenganKi = 98, lenganKa = -14, buka = 48, siku = 26, tinggi = 1.03f };
    static readonly Pose Darat = new() { pahaKi = 66, pahaKa = 60, lututKi = 116, lututKa = 108, badan = 34, lenganKi = 24, lenganKa = 18, buka = 40, siku = 30, tinggi = .88f };
    static readonly Pose LariNaik = new() { pahaKi = 84, pahaKa = -34, lututKi = 70, lututKa = 22, ujung = 26, badan = 6, lenganKi = -48, lenganKa = 108, buka = 20, siku = 42, tinggi = 1.06f };
    static readonly Pose LariTurun = new() { pahaKi = -30, pahaKa = 58, lututKi = 58, lututKa = 24, ujung = 8, badan = 10, lenganKi = 84, lenganKa = -34, buka = 34, siku = 38, tinggi = 1.02f };
    readonly Transform akar, model, dada, dada1, kepala; readonly Transform[] paha, betis, kaki, lengan, siku; Pose kini = Diam; float tapak = 1; bool balik, tadiSiap;
    public Lompatan(Transform akar, Transform model) {
        this.akar = akar; this.model = model; var semua = model.GetComponentsInChildren<Transform>(); Transform T(string n) => semua.First(x => x.name.EndsWith(":" + n) || x.name == n); Transform[] D(string n) => new[] { T("Left" + n), T("Right" + n) };
        dada = T("Spine"); dada1 = T("Spine1"); kepala = T("Head"); paha = D("UpLeg"); betis = D("Leg"); kaki = D("Foot"); lengan = D("Arm"); siku = D("ForeArm");
    }
    /// naik: 1 saat lepas landas, 0 di puncak, -1 saat jatuh. siap dan mendarat: 0..1 sisa waktunya. lari: 0..1.
    public void Terapkan(bool siap, bool udara, float naik, float mendarat, float lari) {
        if (siap && !tadiSiap) balik = !balik; tadiSiap = siap;
        var sasaran = siap ? Campur(Ancang, Diam, lari * .45f) : udara ? Campur(naik > .55f ? Regang : naik > .1f ? Puncak : Jangkau, naik > .1f ? LariNaik : LariTurun, lari) : mendarat > .5f ? Campur(Darat, Diam, lari * .6f) : Diam; if (balik) sasaran = Cermin(sasaran);
        var h = 1 - Mathf.Exp(-(siap ? 34 : udara ? 17 : mendarat > .5f ? 32 : 11) * Time.deltaTime); kini = Campur(kini, sasaran, h); tapak = Mathf.Lerp(tapak, udara ? 0 : 1, h);
        if (!siap && !udara && mendarat <= 0 && Mathf.Abs(kini.lututKi) < .3f && Mathf.Abs(kini.lenganKi) < .3f) { kini = Diam; model.localScale = Vector3.one; return; }
        model.localScale = new Vector3(1 / Mathf.Sqrt(kini.tinggi), kini.tinggi, 1 / Mathf.Sqrt(kini.tinggi));
        var kanan = akar.right; var depan = akar.forward; var asal = kaki.Select(k => k.position).ToArray(); var putar = kaki.Select(k => k.rotation).ToArray();
        void Tekuk(Transform t, float d) => t.rotation = Quaternion.AngleAxis(d, kanan) * t.rotation;
        Tekuk(dada, kini.badan * .5f); Tekuk(dada1, kini.badan * .5f); Tekuk(kepala, -kini.badan * .7f);
        for (var i = 0; i < 2; i++) {
            Tekuk(paha[i], -(i == 0 ? kini.pahaKi : kini.pahaKa)); Tekuk(betis[i], i == 0 ? kini.lututKi : kini.lututKa); kaki[i].rotation = Quaternion.AngleAxis(kini.ujung, kanan) * putar[i];
            lengan[i].rotation = Quaternion.AngleAxis(-(i == 0 ? kini.lenganKi : kini.lenganKa), kanan) * Quaternion.AngleAxis(i == 0 ? -kini.buka : kini.buka, depan) * lengan[i].rotation; Tekuk(siku[i], -kini.siku);
        }
        // Di tanah: pinggul yang turun, telapak tetap menempel. Di udara: kaki yang terangkat ke badan
        var geser = (asal[0] + asal[1] - kaki[0].position - kaki[1].position) / 2; geser.y = Mathf.Min(asal[0].y, asal[1].y) - Mathf.Min(kaki[0].position.y, kaki[1].position.y); model.position += geser * tapak;
    }
    static Pose Cermin(Pose p) { (p.pahaKi, p.pahaKa) = (p.pahaKa, p.pahaKi); (p.lututKi, p.lututKa) = (p.lututKa, p.lututKi); (p.lenganKi, p.lenganKa) = (p.lenganKa, p.lenganKi); return p; }
    static Pose Campur(Pose a, Pose b, float t) => new() {
        pahaKi = Mathf.Lerp(a.pahaKi, b.pahaKi, t), pahaKa = Mathf.Lerp(a.pahaKa, b.pahaKa, t), lututKi = Mathf.Lerp(a.lututKi, b.lututKi, t), lututKa = Mathf.Lerp(a.lututKa, b.lututKa, t), ujung = Mathf.Lerp(a.ujung, b.ujung, t), badan = Mathf.Lerp(a.badan, b.badan, t),
        lenganKi = Mathf.Lerp(a.lenganKi, b.lenganKi, t), lenganKa = Mathf.Lerp(a.lenganKa, b.lenganKa, t), buka = Mathf.Lerp(a.buka, b.buka, t), siku = Mathf.Lerp(a.siku, b.siku, t), tinggi = Mathf.Lerp(a.tinggi, b.tinggi, t) };
}
