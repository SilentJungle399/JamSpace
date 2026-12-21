<template>
	<div class="workspace">
		<queue />
		<main class="main-workspace">
			<ChatArea v-if="currTab === 'chat'" />
			<Lyrics v-if="currTab === 'lyrics'" :lyrics="lyrics" />
		</main>
		<PlayerSeekbar :draggable="!!true" />
		<PlayerRoot @switchTab="(tab: string) => (currTab = tab)" />
	</div>
</template>

<script setup lang="ts">
import { useQueue, usePlayer, useChat, useUsers, useAuth } from "~/store";
const { $io } = useNuxtApp();
const queueData = useQueue();
const player = usePlayer();
const chat = useChat();
const users = useUsers();
const auth = useAuth();
const token = computed(() => auth.token);
const current = computed(() => queueData.current);
const playing = computed(() => player.playing);
const currTab = ref("chat");
const lyrics = ref<LyricsLine[]>([]);
const onYouTubeIframeAPIReady = () => {
	if (player.YTplayer) return;
	const playerElement = document.getElementById("player");
	if (!playerElement) return;
	player.setYTplayer(
		new YT.Player(playerElement, {
			height: "600",
			width: "600",
			playerVars: {
				autoplay: 1,
				controls: 0,
				autohide: 1,
				wmode: "opaque",
				origin: window.location.href,
			},
			events: {
				...player.events,
				onReady: player.onReady,
			},
		})
	);
};
const login = () => {
	const storedToken = localStorage.getItem("token");
	$io.emit("validateToken", storedToken, (user: UserData | null) => {
		if (storedToken && user) {
			auth.setAuth({ token: storedToken, user });
			users.addKnownUser(user);
		} else if (!user) users.addAnonUser();
	});
};
const fetchLyrics = async () => {
	if (!current.value) return [];
	const { data } = await useFetch(
		"/api/lyrics?query=" + encodeURIComponent(current.value.title),
		{
			headers: {
				"Content-Type": "application/json",
				Authorization: localStorage.getItem("token") ?? "",
			},
		}
	);
	return data.value as LyricsLine[];
};
onMounted(() => {
	// The API can become ready before the app mounts, so install the callback
	// before loading the script and check for the already-loaded case as well.
	window.onYouTubeIframeAPIReady = onYouTubeIframeAPIReady;
	if (window.YT?.Player) {
		onYouTubeIframeAPIReady();
	} else if (!document.querySelector('script[src="https://www.youtube.com/iframe_api"]')) {
		const scriptTag = document.createElement("script");
		scriptTag.src = "https://www.youtube.com/iframe_api";
		document.head.appendChild(scriptTag);
	}
	chat.loadMessages();
	$io.on("newIncomingMessage", (message: any) => chat.addMessage(message));
	$io.on("partyCleared", () => chat.clear());
	$io.on("connect", login);
	$io.on("userJoin", (user: UserData | null) =>
		user ? users.addKnownUser(user) : users.addAnonUser()
	);
	$io.on("userLeave", (user: string | null) =>
		user ? users.removeKnownUser(user) : users.removeAnonUser()
	);
	$io.on("playerState", (state: PlayerState) => {
		queueData.setQueue(state.queue);
		queueData.setCurrent(state.song);
		if (!state.song) {
			lyrics.value = [];
			if (playing.value) player.stop(true);
		}
		if (
			state.currentTime - 5 > player.currentTime() ||
			state.currentTime + 5 < player.currentTime()
		)
			player.seek(state.currentTime, true);
		state.playing ? player.play(undefined, true) : player.pause(undefined, true);
		player.setState({ _autoplay: state.autoplay, _loop: state.loop });
		if (state.anonUsers || state.knownUsers)
			users.setUsers({ known: state.knownUsers || [], anon: state.anonUsers || 0 });
	});
	// $io.on("lyricsResponse", () =>
	// 	setTimeout(async () => {
	// 		lyrics.value = await fetchLyrics();
	// 	}, 2000)
	// );
	$io.emit(
		"roomUsersRequest",
		({ userlist, anonUsers }: { userlist: UserData[]; anonUsers: number }) =>
			users.setUsers({ known: userlist, anon: anonUsers })
	);
	setInterval(() => chat.reorder(), 5000);
});
</script>

<style>
:root {
	font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI",
		sans-serif;
	color: #f4f5f8;
	background: #151729;
	font-synthesis: none;
	text-rendering: optimizeLegibility;
	--app-bg: #151729;
	--surface: #1c1f34;
	--surface-2: #23263e;
	--border: #30334b;
	--accent: #a9aabd;
	--accent-bg: #2a2d45;
	--green: #6bc8ad;
	--green-bg: #243d3a;
	--text: #f4f5f8;
	--muted: #9699aa;
	--disabled: #686c80;
}
* {
	box-sizing: border-box;
}
body {
	margin: 0;
	background: var(--app-bg);
	color: var(--text);
	user-select: none;
}
button,
input {
	font: inherit;
	color: inherit;
}
button {
	cursor: pointer;
}
::-webkit-scrollbar {
	width: 7px;
	height: 7px;
}
::-webkit-scrollbar-track {
	background: transparent;
}
::-webkit-scrollbar-thumb {
	background: #373a50;
	border-radius: 8px;
}
.workspace {
	min-height: 100vh;
}
.main-workspace {
	position: fixed;
	left: 320px;
	right: 0;
	top: 0;
	bottom: 96px;
	display: flex;
	flex-direction: column;
	min-width: 0;
}
.workspace-header {
	height: 88px;
	flex: 0 0 88px;
	padding: 0 38px;
	display: flex;
	align-items: center;
	justify-content: space-between;
	border-bottom: 1px solid var(--border);
	background: var(--app-bg);
}
.eyebrow {
	font-size: 10px;
	letter-spacing: 0.13em;
	font-weight: 700;
	color: var(--muted);
}
.workspace-header h1 {
	margin: 5px 0 0;
	font-size: 21px;
	letter-spacing: -0.035em;
}
.tab-switch {
	display: flex;
	padding: 4px;
	background: var(--surface-2);
	border-radius: 9px;
	gap: 3px;
}
.tab-switch button {
	display: flex;
	align-items: center;
	gap: 7px;
	padding: 8px 12px;
	border: 0;
	border-radius: 7px;
	color: var(--muted);
	background: transparent;
	font-size: 12px;
	font-weight: 600;
}
.tab-switch .material-symbols-outlined {
	font-size: 17px;
}
.tab-switch button.active {
	color: #fff;
	background: #343750;
	box-shadow: 0 1px 2px #0003;
}
</style>
