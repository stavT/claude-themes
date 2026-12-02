void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = fragCoord / iResolution.xy;
    vec2 cell = floor(uv * vec2(90.0, 50.0));
    float n = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
    vec2 local = fract(uv * vec2(90.0, 50.0)) - 0.5;
    float twinkle = 0.65 + 0.35 * sin(iTime * 1.7 + n * 20.0);
    float star = smoothstep(0.045, 0.0, length(local)) * step(0.975, n) * twinkle;
    vec3 sky = vec3(0.04, 0.06, 0.12) + vec3(0.02, 0.03, 0.05) * uv.y;
    fragColor = vec4(sky + vec3(0.28, 0.34, 0.42) * star, 1.0);
}
