<script setup>
import { ref } from 'vue'; import { useAuthStore } from '../stores/auth';
const auth=useAuthStore(); const msg=ref('');
async function upload(e){ const fd=new FormData(); fd.append('file',e.target.files[0]); const r=await fetch('/api/admin/upload-timetable',{method:'POST',headers:{Authorization:`Bearer ${auth.token}`},body:fd}); msg.value=JSON.stringify(await r.json()); }
async function sw(enabled){ const r=await fetch(`/api/admin/system-switch/${enabled}`,{method:'POST',headers:auth.headers()}); msg.value=JSON.stringify(await r.json()); }
</script><template><main class="min-h-screen bg-slate-100 p-4"><div class="max-w-2xl mx-auto bg-white rounded-3xl p-5"><h1 class="text-2xl font-black">Admin Panel</h1><input type="file" accept=".csv,.xlsx,.xls" @change="upload" class="my-4"/><div class="flex gap-2"><button @click="sw(true)" class="bg-green-600 text-white p-3 rounded-xl">Enable</button><button @click="sw(false)" class="bg-red-600 text-white p-3 rounded-xl">Disable</button><a href="/api/admin/reports.csv" class="bg-blue-600 text-white p-3 rounded-xl">Export CSV</a></div><pre class="mt-4">{{ msg }}</pre></div></main></template>
