"""Synthetic retry example + real journal CLI. No network or personal vault access."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def retry_test(deduplicate, by_content=False):
    orders=[]
    def submit(key,lose_response=False):
        if by_content:
            key="same basket"
        if not deduplicate or key not in orders:
            orders.append(key)
        if lose_response:
            raise TimeoutError
    try:
        submit("order-A",True)
    except TimeoutError:
        submit("order-A")
    after_retry=len(orders)
    submit("order-B")
    return after_retry,len(orders)


def demo(output, lang="zh"):
    baseline=retry_test(False)
    fixed=retry_test(True)
    by_content=retry_test(True,by_content=True)
    if baseline!=(2,3) or fixed!=(1,2) or by_content!=(1,1):
        raise RuntimeError("Unexpected order count")
    print("Naive retry / independent order",baseline)
    print("By content",by_content)
    print("By operation ID",fixed)
    en=lang=="en"
    def tr(c,e):
        return e if en else c
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)
        project=base/"PaperShop"
        project.mkdir()
        def run(*args, data=None):
            return json.loads(subprocess.check_output([sys.executable,"-B",
                str(Path(__file__).resolve().parent/"dev-journal/scripts/journal.py"),
                "--root",str(project),*args],input=json.dumps(data),text=True,
                env=dict(os.environ,DEV_JOURNAL_HOME=str(base/"vault"))))
        run("enable")
        run("language",lang)
        topic=tr("幂等性","Idempotency")
        def record(key,what,basis,learn,caution,practice,**extra):
            insight=dict(topic=topic,basis=basis,learn=learn,caution=caution,next=practice,**extra)
            return run("add",data=dict(key=key,what=what,why=learn,expect=practice,
                check=practice,actual=basis,insights=[insight]))["id"]
        ref=record("order",tr("超时后的订单提交","Order retry"),
            tr("丢失首次响应后重试，按操作标识去重只留下 1 单。","One order remained after losing the first response and retrying."),
            tr("客户端没等到响应时，服务端可能已写入。","The server may have committed before the timeout."),
            tr("按内容去重会误拦独立购买。","Identical purchases may be intentional."),
            tr("换一个操作标识，再购买相同商品。","Repeat the purchase with a new operation ID."))
        run("verify",data=dict(key="tested",ref=ref,state="符合",actual=tr("新购后共 2 单","Two orders after a new purchase"),evidence="retry_test(True)"))
        refund=record("refund",tr("退款重试的验收条件","Refund retry criteria"),
            tr("示例需求区分同一笔退款重试和两次独立退款。仅完成方案。","The example spec separates retries from independent refunds. Design only."),
            tr("操作标识表示一次业务意图。重试沿用原标识，新申请使用新标识。","Keep the ID for retries and issue a new one for a new request."),
            tr("顺序执行的测试无法证明并发安全。","A sequential test cannot establish concurrency safety."),
            tr("并发发送两次相同标识，核对实际退款流水。","Simulate concurrent retries and check the ledger."),
            reuse=ref,application=tr("示例开发者将订单用例迁移到了退款验收。","The fictional author adapted the order test for refunds."))
        run("ask",data=dict(key="lesson",latest=run("status")["latest"],question=tr("如何判断一次重试？","What identifies a retry?")))
        run("finish",data=dict(key="lesson",question=tr("如何判断一次重试？","What identifies a retry?"),
            answer=tr("按同一业务意图标识。","By the operation ID."),summary=tr("先定义一次操作，再写重试测试。","Define the operation before writing retry tests.")))
        # Fictional user feedback, bound to the actual synthetic source IDs.
        for dimension,value,fields in [
            ("novelty","known",{}),
            ("risk","caught",{"note":tr("提醒让我补了新购用例，发现按内容去重会误拦第二次购买。",
                                        "The warning led me to check a second purchase and spot an overbroad rule.")}),
            ("reuse","applied",{"target":refund})]:
            run("feedback",data=dict(key=dimension,dimension=dimension,value=value,source=ref,topic=topic,**fields))
        page=run("dashboard")
        html=page["html"].replace("Offline snapshot" if en else "离线快照",tr("虚构示例","Synthetic example"))
        output.write_text(html,encoding="utf-8")
        print(page["counts"])


if __name__=="__main__":
    demo(Path(sys.argv[1] if len(sys.argv)>1 else "demo.html"),sys.argv[2] if len(sys.argv)>2 else "zh")
