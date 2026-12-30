Shader "UstaDoner/Gok" {
    SubShader {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            struct v2f { float4 pos : SV_POSITION; float3 dir : TEXCOORD0; };
            v2f vert (float4 v : POSITION) { v2f o; o.pos = UnityObjectToClipPos(v); o.dir = v.xyz; return o; }
            float n(float2 p) { return frac(sin(dot(p, float2(12.9898, 78.233))) * 43758.5453); }
            float sn(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
                return lerp(lerp(n(i), n(i + float2(1,0)), f.x), lerp(n(i + float2(0,1)), n(i + float2(1,1)), f.x), f.y); }
            fixed4 frag (v2f i) : SV_Target {
                float3 d = normalize(i.dir);
                float3 c = lerp(float3(0.82,0.89,0.95), float3(0.30,0.55,0.86), saturate(d.y * 1.6));
                float2 p = d.xz / (d.y + 0.25) * 2.2;
                float cl = sn(p) * 0.6 + sn(p * 2.7) * 0.3 + sn(p * 6.1) * 0.1;
                c = lerp(c, float3(1,0.98,0.95), smoothstep(0.55, 0.8, cl) * saturate(d.y * 4));
                float s = saturate(dot(d, normalize(float3(0.32, 0.7, -0.64))));
                c += float3(1,0.85,0.6) * (pow(s, 600) + pow(s, 12) * 0.2);
                return fixed4(c, 1);
            }
            ENDCG
        }
    }
}
