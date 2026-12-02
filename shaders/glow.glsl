void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = fragCoord / iResolution.xy;
    vec2 lamp = uv - vec2(0.72, 0.78);
    lamp.x *= iResolution.x / iResolution.y;
    float glow = exp(-dot(lamp, lamp) * 18.0);
    float pulse = 0.75 + 0.25 * sin(iTime * 2.2);
    vec3 night = vec3(0.03, 0.06, 0.09);
    vec3 warm = vec3(0.91, 0.66, 0.29) * glow * pulse;
    fragColor = vec4(night + warm, 1.0);
}
