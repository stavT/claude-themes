void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = fragCoord / iResolution.xy;
    vec3 night = vec3(0.03, 0.07, 0.05);
    vec3 col = night;
    for (int i = 0; i < 7; i++) {
        float id = float(i);
        vec2 fly = vec2(
            0.55 + 0.28 * sin(iTime * 0.35 + id * 1.7),
            0.35 + 0.25 * cos(iTime * 0.28 + id * 2.1)
        );
        vec2 delta = uv - fly;
        delta.x *= iResolution.x / iResolution.y;
        float lamp = exp(-dot(delta, delta) * 90.0);
        col += vec3(0.90, 0.72, 0.28) * lamp;
    }
    fragColor = vec4(col, 1.0);
}
