<script setup>
import { onMounted, ref } from 'vue'; import { useAuthStore } from '../stores/auth'; import CourseCard from '../components/CourseCard.vue'; import AttendanceModal from '../components/AttendanceModal.vue';
const auth=useAuthStore(); const card=ref(null); const modal=ref(false); const error=ref('');
async function load(){ const res=await fetch('/api/student/current-card',{headers:auth.headers()}); card.value=await res.json(); }
async function mark(matricule){ error.value=''; const res=await fetch('/api/student/mark-attendance',{method:'POST',headers:auth.headers(),body:JSON.stringify({session_id:card.value.session_id,matricule,device_fingerprint_hash:auth.fp})}); if(!res.ok){ error.value=(await res.json()).detail||'Unable to mark attendance'; return; } modal.value=false; await load(); }
onMounted(()=>{ load(); setInterval(load,30000); });
</script><template><div><div v-if="error" class="fixed top-3 left-3 right-3 z-10 bg-red-600 text-white p-3 rounded-xl">{{ error }}</div><CourseCard :card="card" @mark="modal=true" @expired="load"/><AttendanceModal :open="modal" @close="modal=false" @submit="mark"/></div></template>
