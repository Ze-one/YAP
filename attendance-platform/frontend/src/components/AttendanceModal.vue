<script setup>
import { ref } from 'vue';
const props=defineProps({open:Boolean}); const emit=defineEmits(['close','submit']); const matricule=ref(''); const busy=ref(false);
async function submit(){ busy.value=true; await emit('submit', matricule.value); busy.value=false; matricule.value=''; }
</script><template><div v-if="open" class="fixed inset-0 bg-black/60 flex items-center justify-center p-4"><div class="bg-white rounded-3xl p-6 w-full max-w-sm"><h2 class="font-bold text-xl mb-2">Confirm Matricule</h2><input v-model="matricule" class="w-full border rounded-xl p-3 mb-4" placeholder="Enter your matricule"/><button :disabled="busy" @click="submit" class="w-full bg-green-600 text-white rounded-xl p-3 font-bold">Submit</button><button @click="emit('close')" class="w-full mt-2 text-slate-500">Cancel</button></div></div></template>
