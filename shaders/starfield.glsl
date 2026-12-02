void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = fragCoord / iResolution.xy;
    vec3 color = vec3(0.025, 0.04, 0.08) + vec3(0.035, 0.045, 0.08) * uv.y;
    for (int layer = 0; layer < 3; layer++) {
        float depth = float(layer) + 1.0;
        float scale = 28.0 + float(layer) * 34.0;
        vec2 drift = vec2(iTime * (0.012 * depth), iTime * (0.004 * float(layer)));
        vec2 cell = floor(uv * vec2(scale, scale * 0.55) + drift);
        vec2 local = fract(uv * vec2(scale, scale * 0.55) + drift) - 0.5;
        float n = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
        float twinkle = 0.45 + 0.55 * sin(iTime * (0.8 + 0.35 * depth) + n * 18.0);
        float radius = 0.07 / depth;
        float star = smoothstep(radius, 0.0, length(local)) * step(0.90 + 0.02 * float(layer), n) * twinkle;
        float gain = 0.22 + 0.10 * depth;
        color += vec3(0.72, 0.82, 1.0) * star * gain;
    }
    float band = abs(uv.y - 0.42 - 0.03 * sin(uv.x * 5.0 + iTime * 0.25));
    float streak = smoothstep(0.02, 0.0, band) * (0.35 + 0.65 * fract(uv.x * 2.5 - iTime * 0.12));
    color += vec3(0.25, 0.38, 0.62) * streak * 0.16;
    fragColor = vec4(color, 1.0);
}
