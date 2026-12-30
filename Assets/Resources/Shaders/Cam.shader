Shader "UstaDoner/Cam" {
    Properties { _Color ("Renk", Color) = (0.55,0.75,0.95,0.16) }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" }
        Cull Off
        CGPROGRAM
        #pragma surface surf Lambert alpha:fade
        fixed4 _Color;
        struct Input { float3 viewDir; float3 worldPos; };
        void surf (Input IN, inout SurfaceOutput o) {
            half f = pow(1 - saturate(abs(dot(normalize(IN.viewDir), o.Normal))), 2);
            half streak = smoothstep(0.92, 1.0, sin((IN.worldPos.x + IN.worldPos.y * 0.6) * 2.2));
            o.Albedo = _Color.rgb * 0.4; o.Emission = _Color.rgb * (0.25 + f * 0.6 + streak * 0.5);
            o.Alpha = saturate(_Color.a + f * 0.4 + streak * 0.12);
        }
        ENDCG
    }
}
