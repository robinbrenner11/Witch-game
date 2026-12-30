shader_type canvas_item;
// Unentdecktes im Grimoire: nur der Umriss des Bildes in Tusche, innen
// schraffiert. So ahnt man die Form, ohne dass das Buch etwas verrät.
uniform vec4 ink : source_color = vec4(0.306, 0.204, 0.275, 1.0);
uniform vec4 hatch : source_color = vec4(0.416, 0.314, 0.345, 1.0);
uniform vec4 wash : source_color = vec4(0.306, 0.204, 0.275, 0.16);
uniform int spacing = 3;
// Halbschatten und Leuchten der Tafeln zählen nicht zur Form.
const float SOLID = 0.97;

// 1 innerhalb des Bildes, 0 außerhalb: Am Bildrand soll auch eine Kante sein.
float inside(vec2 uv) {
	vec2 low = step(vec2(0.0), uv);
	vec2 high = step(uv, vec2(1.0));
	return low.x * low.y * high.x * high.y;
}

void fragment() {
	vec2 dx = vec2(TEXTURE_PIXEL_SIZE.x, 0.0);
	vec2 dy = vec2(0.0, TEXTURE_PIXEL_SIZE.y);
	if (texture(TEXTURE, UV).a < SOLID) {
		COLOR = vec4(0.0);
	} else {
		float around = min(
				min(texture(TEXTURE, UV + dx).a * inside(UV + dx), texture(TEXTURE, UV - dx).a * inside(UV - dx)),
				min(texture(TEXTURE, UV + dy).a * inside(UV + dy), texture(TEXTURE, UV - dy).a * inside(UV - dy)));
		ivec2 p = ivec2(UV / TEXTURE_PIXEL_SIZE);
		COLOR = around < SOLID ? ink : ((p.x + p.y) % spacing == 0 ? hatch : wash);
	}
}
