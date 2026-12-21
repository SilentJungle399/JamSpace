<template>
	<div class="playersection">
		<div id="player" style="display: none"></div>
		<div class="song-details" v-if="current">
			<img :src="current.thumbnail" :alt="current.title" />
			<div class="song-description">
				<div class="song-title" :title="current.title">{{ current.title }}</div>
				<div class="song-artist" :title="current.artist">
					{{ current.artist }} <span>· Added by {{ current.addedBy ?? "Unknown" }}</span>
				</div>
			</div>
		</div>
		<div v-else class="song-details empty-track">
			<div class="empty-art"><span class="material-symbols-outlined">music_note</span></div>
			<div class="song-description">
				<div class="song-title">Nothing playing yet</div>
				<div class="song-artist">Choose a track from the queue</div>
			</div>
		</div>
		<div class="player-center">
			<div class="controls">
				<button
					class="control autoplay"
					aria-label="Toggle autoplay"
					@click="$io.emit('toggleAutoplay', token)"
					:class="{ enabled: autoplay }"
				>
					<span class="material-symbols-outlined">autoplay</span>
				</button>
				<button
					class="control"
					aria-label="Previous track"
					:disabled="!current"
					@click="queueData.previous"
				>
					<span class="material-symbols-outlined">skip_previous</span>
				</button>
				<button
					class="control playpause"
					id="playpause"
					:disabled="!current"
					:aria-label="playing ? 'Pause' : 'Play'"
				>
					<span class="material-symbols-outlined" v-if="playing" @click="player.pause"
						>pause</span
					><span class="material-symbols-outlined" v-else @click="player.play"
						>play_arrow</span
					>
				</button>
				<button
					class="control"
					aria-label="Next track"
					:disabled="!current"
					@click="$io.emit('queueUpdate', 'nextSong', token)"
				>
					<span class="material-symbols-outlined">skip_next</span>
				</button>
				<button
					class="control repeat"
					aria-label="Toggle repeat"
					:disabled="!current"
					@click="$io.emit('setLoop', token, loop === 1 ? 2 : 3)"
				>
					<span class="material-symbols-outlined" :class="{ enabled: loop > 1 }">{{
						loop === 3 ? "repeat_one" : "repeat"
					}}</span>
				</button>
			</div>
		</div>
		<div class="extrabuttons">
			<PlayerVolume /><button
				class="utility"
				aria-label="View listeners"
				@mouseenter="hovering = true"
				@focus="hovering = true"
				@mouseleave="hovering = false"
				@blur="hovering = false"
			>
				<span class="material-symbols-outlined">group</span>
			</button>
		</div>
	</div>
	<UserList :style="`opacity:${hovering ? '1' : '0'};z-index:${hovering ? '100' : '-1'}`" />
</template>
<script setup lang="ts">
import { useQueue, usePlayer, useAuth } from "~/store";
const { $io } = useNuxtApp();
const queueData = useQueue();
const player = usePlayer();
const auth = useAuth();
const token = computed(() => auth.token);
const current = computed(() => queueData.current);
const playing = computed(() => player.playing);
const autoplay = computed(() => player.autoplay);
const loop = computed(() => player.loop);
const emits = defineEmits(["switchTab"]);
const hovering = ref(false);
const switchTab = (tab: string) => emits("switchTab", tab);
</script>
<style>
.playersection {
	position: fixed;
	z-index: 30;
	left: 0;
	right: 0;
	bottom: 0;
	height: 96px;
	background: #1c1f34;
	border-top: 1px solid var(--border);
	display: grid;
	grid-template-columns: minmax(260px, 1fr) minmax(300px, 1fr) minmax(260px, 1fr);
	align-items: center;
	padding: 11px 25px 8px;
}
.song-details {
	display: flex;
	align-items: center;
	gap: 12px;
	min-width: 0;
}
.song-details > img,
.empty-art {
	height: 54px;
	width: 54px;
	flex: 0 0 54px;
	object-fit: cover;
	border-radius: 8px;
	box-shadow: 0 2px 5px #0005;
}
.empty-art {
	display: grid;
	place-items: center;
	background: #23263e;
	color: #85899c;
}
.empty-art .material-symbols-outlined {
	font-size: 22px;
}
.song-description {
	min-width: 0;
	max-width: 350px;
}
.song-title {
	overflow: hidden;
	text-overflow: ellipsis;
	white-space: nowrap;
	font-size: 12px;
	font-weight: 700;
	letter-spacing: -0.01em;
}
.song-artist {
	overflow: hidden;
	text-overflow: ellipsis;
	white-space: nowrap;
	margin-top: 5px;
	color: #9699aa;
	font-size: 10px;
}
.song-artist span {
	color: #85899c;
}
.favorite {
	font-size: 17px;
	color: #9699aa;
	margin-left: 2px;
}
.player-center {
	display: flex;
	flex-direction: column;
	align-items: center;
	gap: 2px;
}
.controls {
	display: flex;
	align-items: center;
	gap: 12px;
}
.control,
.utility {
	border: 0;
	background: transparent;
	padding: 6px;
	color: #a0a3b3;
	display: grid;
	place-items: center;
	border-radius: 8px;
	transition: color 0.16s, background 0.16s;
}
.control:hover,
.utility:hover {
	color: #e1e2e8;
	background: #2a2d45;
}
.control:disabled {
	color: #62667b;
	cursor: default;
	background: transparent;
}
.control .material-symbols-outlined {
	font-size: 20px;
}
.control.enabled .material-symbols-outlined,
.repeat .material-symbols-outlined.enabled {
	color: #9899a5;
}
.control.playpause {
	height: 39px;
	width: 39px;
	border-radius: 50%;
	background: #f5f5f7;
	color: #151729;
	margin: 0 2px;
	box-shadow: 0 3px 8px #0004;
}
.control.playpause:hover {
	background: #fff;
	color: #151729;
}
.control.playpause:disabled {
	background: #41445c;
	color: #85899c;
}
.control.playpause .material-symbols-outlined {
	font-size: 25px;
}
.player-caption {
	display: flex;
	align-items: center;
	gap: 6px;
	font-size: 9px;
	color: #85899c;
}
.caption-separator {
	color: #777b8e;
}
.extrabuttons {
	display: flex;
	align-items: center;
	justify-content: flex-end;
	gap: 8px;
}
.utility .material-symbols-outlined {
	font-size: 19px;
}
.userlist {
	color: #f4f5f8 !important;
	background: #1c1f34 !important;
	border: 1px solid var(--border);
	box-shadow: 0 10px 32px #0006 !important;
	border-radius: 12px !important;
}
.user-permission {
	color: #9699aa !important;
}
.pfp {
	background: #2a2d45 !important;
	color: #9899a5;
}
</style>
