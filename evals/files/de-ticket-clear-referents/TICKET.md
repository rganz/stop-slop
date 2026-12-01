Betroffen ist nginx 1.24 und hat HTTP/2 aktiv. Ein Update ist deshalb dringend.

Unsere Configs schalten HTTP/2, HTTP/3 und den Mail-Proxy nicht ein und nutzen weder mirror noch SSI. Damit greift keiner der veröffentlichten Exploits. Die CI verwendet aber dieselbe Basis. Weil das Image gleich bleibt, ändert sich nichts.
