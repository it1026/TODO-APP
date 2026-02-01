<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'
import axios from 'axios'
import dayjs from 'dayjs'
import 'dayjs/locale/ja'
dayjs.locale('ja')

defineProps<{ msg: string }>()

const formatDisplayDate = (date: string | null) => {
  if (!date) return ''
  return dayjs(date).format('MM月DD日(ddd) HH時mm分')
}

// 全タスク取得
interface Tasks{ 
  task_id: number
  task: string
  task_limit: string
  create_date: string
  complete_date: string | null
}
const taskList = ref<Tasks[]>([])
const fetchAllTasks = async () => {
  try {
    //タスク全件取得APIにGET実行
    const response = await axios.get<Tasks[]>('http://127.0.0.1:8000/getTasks')
    taskList.value = response.data
  } catch (error) {
    alert('タスクの取得に失敗しました')
  }
}

// ソート順の管理を分ける
const yetIsAsc = ref(true);      // 未完了用
const completedIsAsc = ref(false); // 完了用（完了済みは新しい順をデフォ）

// 未完了リスト専用のソート済みデータ
const sortedYetTasks = computed(() => {
    return [...taskList.value]
        .filter(t => !t.complete_date)
        .sort((a, b) => {
            const dateA = dayjs(a.task_limit).valueOf();
            const dateB = dayjs(b.task_limit).valueOf();
            return yetIsAsc.value ? dateA - dateB : dateB - dateA;
        });
});

// 完了リスト専用のソート済みデータ
const sortedCompletedTasks = computed(() => {
    return [...taskList.value]
        .filter(t => t.complete_date)
        .sort((a, b) => {
            const dateA = dayjs(a.complete_date).valueOf();
            const dateB = dayjs(b.complete_date).valueOf();
            return completedIsAsc.value ? dateA - dateB : dateB - dateA;
        });
});

const getDeadlineClass = (item: Tasks) => {
  const now = dayjs()
  const limit = dayjs(item.task_limit)
  // 完了済みであれば空文字を返却
  if (item.complete_date) return ''
  //期限当日以降判定
  if (limit.isBefore(now) || limit.isSame(now, 'day')) {
    return 'status-danger'
  }
  //期限一日前判定
  if (limit.isSame(now.add(1, 'day'), 'day')) {
    return 'status-warning'
  }
  return ''
}

// タスク登録処理
const task = ref('')
const taskLimit = ref('')
const result = ref(null)
const handleClickTaskSet = async () => {
  try {
    const payload ={
      task: task.value,
      taskLimit: taskLimit.value
    }

    //タスク登録APIにPOST実行
    const taskSetResponse = await axios.post('http://127.0.0.1:8000/setTask', payload)
    result.value = taskSetResponse.data
    // 値をリセット
    task.value = ''
    taskLimit.value = ''
    fetchAllTasks()
  } catch (error) {
    alert('タスクの登録に失敗しました。')
  }
}

// タスク削除処理
const handleClickTaskDelete = async (taskId: number) => {
  try {
    if(!window.confirm("削除しますか？")) return;
    //タスク削除APIにPOST実行
    const taskDeleteResponse = await axios.delete(`http://127.0.0.1:8000/deleteTask/${taskId}`)
    fetchAllTasks()
  } catch (error) {
    alert('タスクの削除に失敗しました。')
  }
}

// タスク完了処理
const toggleComplete = async (item: Tasks) => {
  const newCompleteDate = item.complete_date ? null : new Date().toLocaleString('sv-SE').replace(' ', 'T');

  try {
    //タスク完了日更新APIにPOST実行
    await axios.patch(`http://127.0.0.1:8000/updateCompleteDate/${item.task_id}`, {complete_date: newCompleteDate})
    fetchAllTasks()
  } catch (error) {
    alert("タスク完了の更新に失敗しました")
  }
}

//コンポーネントが読み込まれた時に実行
onMounted(() => {
  fetchAllTasks()
})
</script>

<template>
  <header class="app-header">
    <div class="header-content">
      <span class="logo">
        <a href="http://localhost:5173/" target="_self">
          <img src="../assets/ToDoList_log.png" class="logo"/>
        </a>
      </span>
    </div>
  </header>

  <main class="app-body">
    <!-- タスク登録セクション -->
    <section class="column set-column">
      <div class="list-header">
        <h2>➕タスクを追加</h2>
      </div>
      <div class="input-card">
        <div class="input-group">
          <label>タスク</label>
          <textarea v-model="task" placeholder="例:キーボードを購入する(1000文字以内)"></textarea>
        </div>
        
        <div class="input-group">
          <label>対応期限</label>
          <input type="datetime-local" v-model="taskLimit">
        </div>

        <button type="button" class="submit-button" @click="handleClickTaskSet" :disabled="!task || !taskLimit">
          タスクを追加する
        </button>
      </div>
    </section>

    <!-- 未完了タスク一覧セクション -->
    <section class="column get-column">
      <div class="list-header">
        <h2>⬜未完了タスク一覧</h2>
        <button class="sort-button" @click="yetIsAsc = !yetIsAsc">
          <span class="icon">{{ yetIsAsc ? '⏳' :  '⌛'}}</span>
          {{ yetIsAsc ? '並び替える' : '並び替える' }}
        </button>
      </div>
      <ul class="task-list">
        <li v-if="sortedYetTasks.length === 0" class="empty-state">
          現在取り組むタスクはありません
        </li>
        <TransitionGroup name="list">
          <li v-for="item in sortedYetTasks" :key="item.task_id" class="task-card">
            <div class="task-main">
              <input 
              type="checkbox"
              :checked="false"
              @change="toggleComplete(item)">
              <span class="task-text">{{ item.task }}</span>
            </div>
            <div class="task-info">
              <small :class="getDeadlineClass(item)">⏰期限:{{  formatDisplayDate(item.task_limit) }}</small>
              <button type="button" class="delete-button" @click="handleClickTaskDelete(item.task_id)">削除</button>
            </div>
          </li>
        </TransitionGroup>
      </ul> 
    </section>

    <section class="column done-column">
      <div class="list-header">
        <h2>✅完了タスク一覧</h2>
        <button class="sort-button" @click="completedIsAsc = !completedIsAsc">
        <span class="icon">{{ completedIsAsc ? '⏳' :  '⌛'}}</span>
        {{ completedIsAsc ? '並び替える' : '並び替える' }}
        </button>
      </div>
      <ul class="task-list">
        <li v-if="sortedCompletedTasks.length === 0" class="empty-state">
          現在完了済のタスクはありません
        </li>
        <TransitionGroup name="list">
          <li v-for="item in sortedCompletedTasks" :key="item.task_id" class="task-card">
            <div class="task-main">
              <input 
              type="checkbox"
              :checked="true"
              @change="toggleComplete(item)">
              <span class="task-text-complete">{{ item.task }}</span>
            </div>
            <div class="task-info">
              <small :class="getDeadlineClass(item)">✅完了日:{{  formatDisplayDate(item.complete_date) }}</small>
              <button type="button" class="delete-button" @click="handleClickTaskDelete(item.task_id)">削除</button>
            </div>
          </li>          
        </TransitionGroup>
      </ul> 
    </section>

  </main>
</template>

<style scoped>
.app-header {
 background-color: #90AFC5;
 color: white;
 padding: 10px 20px;
 margin-bottom: 20px;
 box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  align-items: center;
  gap: 10px;
  max-width: 1200px;
  margin: 0 auto;
}

.logo img {
  width: 100px; 
  height: 30px;
  display: block;
}

.app-header h1 {
  margin: 0;
  font-size: 1.5rem;
}

/* 3列レイアウト */
.app-body {
  display: flex;
  justify-content: center;
  gap: 20px;
  padding: 0 20px;
  max-width: 1400px; /* 全体の最大幅 */
  margin: 0 auto;
  align-items: flex-start; /* 列の高さがバラバラでもOK */
}

.column {
  flex: 1;
  min-width: 300px;
  background: #f4f7f9;
  border-radius: 10px;
  padding: 15px;
  /* 画面の高さに合わせて固定（ヘッダー分を引く） */
  height: calc(100vh - 120px); 
  display: flex;
  flex-direction: column; /* 中身を縦に並べる */
}

.column h2 {
  font-size: 1.1rem;
  border-bottom: none;
  padding-bottom: 0;
  margin-bottom: 0;
  text-align: left;
  color: #555;
}


/* リストアイテムをカード形式に */
.task-list { 
  padding: 0;
  list-style: none;
  
  /* ここが重要！ */
  overflow-y: auto; /* 縦方向に溢れたらスクロール */
  flex-grow: 1;     /* 余った高さをすべて使う */
  
  /* スクロールバーを少しオシャレにする（任意） */
  scrollbar-width: thin;
  scrollbar-color: #ccc transparent; 
}

/* スクロールバーのカスタマイズ（Chrome, Safari用） */
.task-list::-webkit-scrollbar {
  width: 6px;
}
.task-list::-webkit-scrollbar-thumb {
  background-color: #ccc;
  border-radius: 10px;
}

.task-card {
  background: white;
  border-radius: 8px;
  padding: 12px;
  margin-bottom: 10px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.task-main { display: flex; align-items: center; gap: 10px; }
.task-info { 
  display: flex; 
  justify-content: space-between; 
  align-items: center;
  border-top: 1px solid #f0f0f0;
  padding-top: 5px;
}

/* 削除ボタン */
.delete-button {
  background-color: #ff4d4d;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  font-weight: bold;
  cursor: pointer;
  transition: opacity 0.2s;
}

.delete-button:hover {
  opacity: 0.8;
}

/* 入力欄カード */
.input-card {
  background-color: #ffffff;
  border: 1px solid #ddd;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* ラベル+入力欄のハッピーセット */
.input-group {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
}

.input-group label {
  font-size: 0.9em;
  font-weight: bold;
  color: #555;
}

/* 入力フォーム */
input[type="datetime-local"],
textarea{
  width: 100%;
  padding: 10px;
  border: 2px solid #030303; /* 通常時は 1px */
  border-radius: 6px;
  font-size: 1em;
  box-sizing: border-box;
  transition: border-width 0.1s ease; /* 太さの変化を滑らかに */
  font-family: inherit;
}

textarea {
  min-height: 100px;
  resize: vertical;
}

input[type="datetime-local"]:focus,
textarea:focus {
  outline: none;
  /* 枠線を 2px にして色を変える */
  border: 2px solid #4a90e2; 
  /* 2pxになった分、paddingを1px削ることで、全体の大きさを変えず「内側に太く」見せる */
  padding: 9px; 
  box-shadow: 0 0 0 2px rgba(74, 144, 226, 0.2);
}

.submit-button{
  background-color: #90AFC5;
  color: white;
  border: none;
  padding: 12px;
  border-radius: 6px;
  font-size: 1em;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.2s;
}

.submit-button:hover {
  background-color: #82a8c4;
}

.submit-button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.task-text {
  display: block;
  word-break: break-all;
  max-width: 400px;
  line-height: 1.5;
  font-size: 1.1em;
  color: #333;
}

.task-text-complete {
  display: block;
  word-break: break-all;
  max-width: 400px;
  line-height: 1.5;
  font-size: 1.1em;
  text-decoration: line-through;
  color: #aaa !important;
}

.status-danger {
  color: #ff4d4d !important;
  font-weight: bold !important;
}

.status-warning {
  color: #ffa500 !important;
  font-weight: bold !important;
}

.empty-state {
  color: #999;
  padding: 40px 0;
  text-align: center;
  font-size: 0.9rem;
}

/* ヘッダー部分を横並びにする */
.list-header {
  display: flex;
  justify-content: space-between; /* 両端に配置 */
  align-items: center;           /* 垂直方向の中央揃え */
  margin-bottom: 15px;
  padding-bottom: 10px;
  border-bottom: 2px solid #ddd; /* 線をここに集約する */
}

.sort-button {
  background-color: #fff;
  color: #90AFC5;
  border: 1px solid #90AFC5;
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: bold;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 4px;
  transition: all 0.2s;
  white-space: nowrap; /* 改行させない */
}

.sort-button:hover {
  background-color: #82a8c4;
  color: #fff;
}

/* リストが動く際のアニメーション設定 */
.list-enter-active,
.list-leave-active {
  transition: all 0.5s ease;
}

/* 入場時（現れるとき）と退場時（消えるとき）の状態 */
.list-enter-from {
  opacity: 0;
  transform: translateX(-30px); /* 左からスライド */
}
.list-leave-to {
  opacity: 0;
  transform: translateX(30px); /* 右に消えていく */
}

/* 移動中のアイテム */
.list-move {
  transition: transform 0.5s ease;
}
</style>
