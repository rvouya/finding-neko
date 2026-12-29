// Langit cerah bergaya anime: gradasi biru dan awan kumulus dua warna yang bergerak pelan
Shader "Neko/LangitAwan" {
    Properties {
        _Atas ("Atas", Color) = (.17, .42, .80, 1)
        _Tengah ("Tengah", Color) = (.42, .67, .93, 1)
        _Kaki ("Kaki langit", Color) = (.80, .89, .96, 1)
        _Terang ("Awan terang", Color) = (1, .985, .96, 1)
        _Teduh ("Awan teduh", Color) = (.70, .79, .92, 1)
        _Banyak ("Banyak awan", Range(0, 1)) = .5
        _Laju ("Laju", Float) = .006
        _Matahari ("Arah matahari", Vector) = (-.6, .7, .35, 0)
    }
    SubShader {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            fixed4 _Atas, _Tengah, _Kaki, _Terang, _Teduh; float _Banyak, _Laju; float4 _Matahari;
            struct v2f { float4 pos : SV_POSITION; float3 arah : TEXCOORD0; };
            v2f vert(appdata_base v) { v2f o; o.pos = UnityObjectToClipPos(v.vertex); o.arah = v.vertex.xyz; return o; }
            float acak(float2 p) { p = frac(p * float2(123.34, 456.21)); p += dot(p, p + 45.32); return frac(p.x * p.y); }
            float derau(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * f * (f * (f * 6 - 15) + 10); return lerp(lerp(acak(i), acak(i + float2(1, 0)), f.x), lerp(acak(i + float2(0, 1)), acak(i + 1), f.x), f.y); }
            // Gumpalan besar menentukan letak awan, gumpalan kecil membuat tepinya bergelembung
            float awan(float2 p) {
                float n = derau(p) * .62 + derau(p * 2.1 + 7.3) * .30, b = 0, a = .5; float2 q = p * 4.3 + 3.1;
                for (int i = 0; i < 4; i++) { b += a * abs(derau(q) * 2 - 1); q = q * 2.07 + 11.7; a *= .5; }
                return n + (b - .32) * .3;
            }
            fixed4 frag(v2f i) : SV_Target {
                float3 d = normalize(i.arah); float h = saturate(d.y);
                float3 c = lerp(_Kaki.rgb, _Tengah.rgb, smoothstep(0, .28, h)); c = lerp(c, _Atas.rgb, smoothstep(.2, .85, h));
                if (d.y > .015) {
                    float2 p = d.xz / (d.y + .28) * 2.1 + _Time.y * _Laju * float2(1, .35);
                    float batas = lerp(.72, .36, _Banyak), n = awan(p), isi = smoothstep(batas, batas + .055, n);
                    float ke = awan(p + normalize(_Matahari.xz) * .11), terang = smoothstep(-.05, .07, n - ke + .02) * .75 + .25 * smoothstep(batas + .30, batas + .05, n);
                    c = lerp(c, lerp(_Teduh.rgb, _Terang.rgb, saturate(terang)), isi * smoothstep(.02, .16, d.y) * .96);
                }
                return fixed4(c, 1);
            }
            ENDHLSL
        }
    }
}
