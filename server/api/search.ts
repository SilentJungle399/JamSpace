import fetch from "node-fetch";

const ytMusicApi = process.env.YTMUSIC_API_URL || "http://localhost:8080";

export default defineEventHandler(async (event) => {
	const url = new URL(event.node.req.url!, "http://localhost");
	const searchResults = await fetch(ytMusicApi + "/search?q=" + url.searchParams.get("query"), {
		headers: {
			Authorization: process.env.YTMUSIC_SECRET!,
		},
	});
	const results = await searchResults.json();
	console.log("Search results:", results);
	return results;
});
