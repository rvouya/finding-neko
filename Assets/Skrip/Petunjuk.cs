using UnityEngine;
/// Satu petunjuk. Urutannya diatur di daftar milik Permainan.
public class Petunjuk : MonoBehaviour {
    public string nama; [TextArea] public string catatan; public float jarak = 1.6f; [HideInInspector] public bool sudah;   // tiap petunjuk cukup diperiksa sekali
    [Header("Gerakan pemain saat memeriksa")] public string gerak = "Looking_Through_Files_Low"; public float mulai = 3, lama = 3;
}
