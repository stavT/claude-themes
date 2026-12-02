void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = fragCoord / iResolution.xy;
    float ridge = sin((uv.x * 6.0) + iTime * 0.15) * 0.04;
    float dune = smoothstep(0.35 + ridge, 0.72 + ridge, uv.y);
    float grain = fract(sin(dot(floor(uv * vec2(180.0, 40.0) + vec2(iTime * 4.0, 0.0)), vec2(17.1, 43.7))) * 900.1);
    vec3 shadow = vec3(0.10, 0.07, 0.04);
    vec3 lit = vec3(0.55, 0.38, 0.16);
    vec3 col = mix(shadow, lit, dune) + grain * 0.03;
    fragColor = vec4(col, 1.0);
}
