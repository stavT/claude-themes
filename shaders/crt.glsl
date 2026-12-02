void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = fragCoord / iResolution.xy;
    float scan = 0.85 + 0.15 * sin(uv.y * iResolution.y * 1.6);
    vec2 eye = uv - vec2(0.78, 0.52);
    eye.x *= iResolution.x / iResolution.y;
    float pulse = 0.55 + 0.45 * abs(sin(iTime * 1.4));
    float dot = smoothstep(0.035, 0.0, length(eye)) * pulse;
    vec3 room = vec3(0.02, 0.02, 0.02) * scan;
    fragColor = vec4(room + vec3(1.0, 0.25, 0.22) * dot, 1.0);
}
