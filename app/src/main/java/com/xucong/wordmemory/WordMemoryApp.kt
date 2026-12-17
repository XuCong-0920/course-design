package com.xucong.wordmemory

import android.app.Application
import com.xucong.wordmemory.data.WordRepository
import com.xucong.wordmemory.data.local.WordDatabase
import com.xucong.wordmemory.data.remote.DictionaryRepository
import com.xucong.wordmemory.data.remote.PrefsDictCache
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch

/**
 * 全局单例容器：只持有数据库与仓库，ViewModel 通过工厂从这里取。
 * 种子的写入放在 Application 里，保证进任意页面时数据都已在准备/已就绪。
 */
class WordMemoryApp : Application() {

    val database: WordDatabase by lazy { WordDatabase.get(this) }

    val repository: WordRepository by lazy { WordRepository(database) }

    /** 在线词典：缓存 7 天，命中缓存时不产生网络请求。 */
    val dictionaryRepository: DictionaryRepository by lazy {
        DictionaryRepository(cache = PrefsDictCache(this))
    }

    override fun onCreate() {
        super.onCreate()
        applicationScope.launch { repository.ensureSeeded() }
    }

    companion object {
        /** 与进程同生命周期的协程作用域，用于不应被页面销毁打断的初始化任务。 */
        val applicationScope: CoroutineScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    }
}
