void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = fragCoord / iResolution.xy;
    vec3 color = vec3(0.02, 0.035, 0.07) + vec3(0.04, 0.05, 0.09) * uv.y;
    for (int layer = 0; layer < 3; layer++) {
        float depth = float(layer) + 1.0;
        float scale = 22.0 + float(layer) * 28.0;
        vec2 drift = vec2(iTime * (0.015 * depth), iTime * (0.006 * float(layer)));
        vec2 scaled = uv * vec2(scale, scale * 0.55) + drift;
        vec2 cell = floor(scaled);
        vec2 local = fract(scaled) - 0.5;
        float n = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
        float twinkle = 0.35 + 0.65 * sin(iTime * (1.1 + 0.4 * depth) + n * 18.0);
        float radius = 0.11 / depth;
        float star = smoothstep(radius, 0.0, length(local)) * step(0.78 + 0.04 * float(layer), n) * twinkle;
        float gain = 0.38 + 0.16 * depth;
        color += vec3(0.78, 0.86, 1.0) * star * gain;
    }
    float band = abs(uv.y - 0.46 - 0.035 * sin(uv.x * 5.0 + iTime * 0.3));
    float streak = smoothstep(0.018, 0.0, band) * (0.4 + 0.6 * fract(uv.x * 2.5 - iTime * 0.15));
    color += vec3(0.30, 0.45, 0.72) * streak * 0.22;
    fragColor = vec4(color, 1.0);
}
