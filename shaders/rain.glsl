void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = fragCoord / iResolution.xy;
    float column = floor(uv.x * 48.0);
    float shift = fract(sin(column * 45.233) * 91.133);
    float fall = fract(uv.y * 1.6 + iTime * (0.15 + shift * 0.35) + shift);
    float streak = smoothstep(0.0, 0.08, fall) * smoothstep(0.28, 0.12, fall);
    vec3 sky = vec3(0.05, 0.05, 0.04);
    vec3 drop = vec3(0.72, 0.78, 0.82) * streak * 0.55;
    fragColor = vec4(sky + drop, 1.0);
}
