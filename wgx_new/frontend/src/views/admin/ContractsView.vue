<template>
  <div class="app-page"><div class="page-hd"><h3>合同管理</h3><button class="bt bt-p" @click="showCreate=true"><i class="bi bi-plus-lg"></i>新增合同</button></div><div class="card"><div class="card-body"><div v-if="list.length" class="tr"><table class="tbl"><thead><tr><th>ID</th><th>合同编号</th><th>合同名称</th><th>签约方</th><th>合同金额</th><th>签订日期</th><th>状态</th><th>操作</th></tr></thead><tbody><tr v-for="it in list" :key="it.id"><td>{{it.id}}</td><td>{{it.contract_no}}</td><td>{{it.name}}</td><td>{{it.party}}</td><td>{{it.amount}}</td><td>{{it.sign_date}}</td><td><span class="badge" :class="sc(it.status)">{{it.status}}</span></td><td><button class="bt bs btp me-1" @click="edit(it)"><i class="bi bi-pencil"></i></button><button class="bt bs btd" @click="del(it.id)"><i class="bi bi-trash"></i></button></td></tr></tbody></table></div><div v-else class="empty">暂无合同数据</div></div></div></div>
</template>
<script setup lang="ts">
import {ref,onMounted} from 'vue';import {managementApi} from '@/api';import {ElMessage} from 'element-plus'
const list=ref<any[]>([]);const showCreate=ref(false)
function sc(s:string){return s==='履约中'?'bg-success':s==='待签署'?'bg-warning':'bg-secondary'}
async function fetch(){try{const r=await managementApi.progressList();list.value=r.data?.data||r.data?.results||[]}catch{list.value=[]}}
function edit(it:any){ElMessage.info('编辑合同:'+it.id)}
async function del(id:number){try{await managementApi.progressDelete(id);fetch();ElMessage.success('删除成功')}catch{}}
onMounted(fetch)
</script>
<style scoped>.app-page{max-width:1400px}.page-hd{display:flex;justify-content:space-between;align-items:center;margin-bottom:20px}.page-hd h3{margin:0;font-weight:700;color:#1a1a2e}.card{background:#fff;border-radius:16px;box-shadow:0 2px 12px rgba(0,0,0,0.06);border:none}.card-body{padding:24px}.tbl{margin:0;width:100%}.tbl th{font-weight:600;color:#6c757d;font-size:13px;border-bottom:2px solid #e9ecef;padding:14px 12px;white-space:nowrap}.tbl td{padding:12px;vertical-align:middle;color:#495057;font-size:14px}.badge{font-size:12px;padding:4px 10px;border-radius:20px}.bg-success{background:#27ae60;color:#fff}.bg-warning{background:#f39c12;color:#fff}.bg-secondary{background:#95a5a6;color:#fff}.empty{text-align:center;padding:60px;color:#adb5bd}.bt-p{background:linear-gradient(135deg,#667eea,#764ba2);border:none;border-radius:10px;padding:10px 20px;font-weight:600;color:#fff}.bs{padding:4px 10px;font-size:13px;border-radius:8px}.btp{border:1px solid #667eea;color:#667eea}.btd{border:1px solid #e74c3c;color:#e74c3c}</style>
