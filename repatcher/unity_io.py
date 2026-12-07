"""Close UnityPy's file-backed streams on Windows after build-time inspection."""
def close_environment(environment):
    seen=set()
    def close_file(file):
        if id(file) in seen:return
        seen.add(id(file))
        for child in (getattr(file,'files',None) or {}).values():close_file(child)
        stream=getattr(getattr(file,'reader',None),'stream',None)
        close=getattr(stream,'close',None)
        if close is not None:close()
    for file in environment.files.values():close_file(file)
