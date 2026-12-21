<template>
	<div class="barcontainer">
		<div
			@click="seek"
			@mouseover="showPeg(true)"
			@mouseout="showPeg(false)"
			@mousedown="down"
			class="seekBar"
			aria-label="Seek playback"
		>
			<div class="progress" :style="`width:${seekbar.progress}%`"></div>
			<div
				id="peg"
				class="progresshandle"
				@mousedown.stop="down"
				:style="`left:${seekbar.progress}%;opacity:${show ? 1 : 0}`"
			></div>
		</div>
	</div>
</template>
<script setup lang="ts">
import { useSeekbar, useAuth } from "~/store";
const props = defineProps({ draggable: { type: Boolean, required: true } }); const seekbar = useSeekbar(); const auth = useAuth(); const { $io } = useNuxtApp();
const token = computed(() => auth.token); const show = ref(false); const lis = ref(false); const dragged = ref(false);
const mousemove = (event: MouseEvent) => seekbar.setProgress((event.clientX * 100) / window.innerWidth);
const showPeg = (ev: boolean) => { if (!seekbar.dragging) show.value = ev; };
const seek = (event: MouseEvent) => { if (!props.draggable || dragged.value) return; const perc = (event.clientX * 100) / window.innerWidth; $io.emit("seekSong", token.value, perc); seekbar.setProgress(perc); };
const removelistener = (event: MouseEvent) => { if (!lis.value) return; window.removeEventListener("mousemove", mousemove); lis.value = false; const perc = (event.clientX * 100) / window.innerWidth; $io.emit("seekSong", token.value, perc); seekbar.setProgress(perc); dragged.value = true; setTimeout(() => { seekbar.setDragging(false); dragged.value = false; }, 0); };
const down = () => { if (props.draggable) { dragged.value = false; window.addEventListener("mousemove", mousemove); lis.value = true; window.addEventListener("mouseup", removelistener); seekbar.setDragging(true); } };
</script>
<style>
.seekBar{position:fixed;z-index:35;bottom:95px;left:0;width:100%;height:3px;background:#373a50;cursor:pointer;user-select:none}.progress{position:absolute;left:0;top:0;height:100%;background:#9899a5;transition:width .08s linear}.progresshandle{position:absolute;top:50%;z-index:2;width:11px;height:11px;border-radius:50%;background:#9899a5;border:2px solid #1c1f34;box-shadow:0 1px 4px #0006;transform:translate(-50%,-50%);transition:opacity .15s}
</style>


