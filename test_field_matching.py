import unittest
from patch_pc_textassets import match_source_field

H=['id','US name','JP name','CN name','US description','JP description','CN description']
def row(name,ja,ko,desc='body',desc_ja='本文',desc_ko='본문'):
    return ['same-id',name,ja,ko,desc,desc_ja,desc_ko]

class FieldMatchingTests(unittest.TestCase):
    def test_father_title_change_does_not_erase_body(self):
        source=[row(f'Drinking dragon liquor with Father {i}/10',f'父と酒 {i}/10',f'아버지와 용의 술 마시기 {i}/10',f'body {i}',f'本文 {i}',f'대사 {i}') for i in range(1,11)]
        for i in range(1,11):
            target=row(f"Drinking dragon's liquor with Father {i}/10",f'父と酒 {i}/10','',f'body {i}',f'変更された本文 {i}','')
            self.assertEqual(match_source_field(source[::-1],H,target,H,'name')[0],f'아버지와 용의 술 마시기 {i}/10')
            self.assertEqual(match_source_field(source[::-1],H,target,H,'description')[0],f'대사 {i}')
    def test_possessive_typography_preserves_dialogue_number(self):
        source=[row(f'Dragon liquor {i}/10','','용의 술 '+str(i)) for i in (1,2)]
        target=row("Dragon’s liquor 2/10",'','')
        self.assertEqual(match_source_field(source,H,target,H,'name'),('용의 술 2','typographic-en'))
    def test_conflicting_translations_are_not_chosen_by_order(self):
        source=[row('Same','同じ','번역 하나'),row('Same','同じ','번역 둘')]
        self.assertEqual(match_source_field(source,H,row('Same','同じ',''),H,'name'),(None,'unresolved'))
    def test_changed_body_is_not_replaced_by_stale_single_id(self):
        source=[row('A','甲','제목','Old meaning','古い意味','옛 의미')]
        target=row('A','甲','','A different meaning','別の意味','')
        self.assertEqual(match_source_field(source,H,target,H,'description'),(None,'unresolved'))

if __name__=='__main__':unittest.main()
