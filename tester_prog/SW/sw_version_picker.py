from Tests.commFunctions import get_params_file, get_product_type, get_static_or_dynamic, get_hw_version, \
    get_16x16_ecos_results, get_is_sau


class SwVersionPicker:
    def __init__(self,current_version_installed):
        self.current_version_installed = current_version_installed
        self.version_to_install = ''

    def pick_version_to_install(self):
        string_to_search = get_product_type().lower() + '_' + get_static_or_dynamic().lower() + '_' + get_hw_version.lower() + '_' +
        if self.current_version_installed < '2.0.0':
            self.version_to_install = get_params_file()['swu']['before_fota_200']
            if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][0]['ku_dynamic_v2_8X8_before_fota_200']
            elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][0]['ku_static_v2_8X8_before_fota_200']
            elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'dynamic' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][0]['ka_dynamic_v2_8X8_before_fota_200']
            elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'static' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][0]['ka_static_v2_8X8_before_fota_200']
            elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_hw_version.lower() == 'v2' and '16' in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][0]['ku_dynamic_v2_16X16_before_fota_200']
            elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static' and get_hw_version.lower() == 'v2' and '16' in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][0]['ku_static_v2_16X16_before_fota_200']
            elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'dynamic' and get_hw_version.lower() == 'v2' and '16' in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][0]['ka_dynamic_v2_16X16_before_fota_200']
            elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'static' and get_hw_version.lower() == 'v2' and '16' in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][0]['ka_static_v2_16X16_before_fota_200']
            elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and get_is_sau():
                self.version_to_install = get_params_file()['swu'][0]['ku_dynamic_v2_8X8_sau_before_fota_200']
            elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and get_is_sau():
                self.version_to_install = get_params_file()['swu'][0]['ku_static_v2_8X8_sau_before_fota_200']
            elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'dynamic' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and get_is_sau():
                self.version_to_install = get_params_file()['swu'][0]['ka_dynamic_v2_8X8_sau_before_fota_200']
            elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'static' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and get_is_sau():
                self.version_to_install = get_params_file()['swu'][0]['ka_static_v2_8X8_sau_before_fota_200']
        else:
            if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][1]['ku_dynamic_v2_8X8_after_fota_200']
            elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][1]['ku_static_v2_8X8_after_fota_200']
            elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'dynamic' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][1]['ka_dynamic_v2_8X8_after_fota_200']
            elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'static' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][1]['ka_static_v2_8X8_after_fota_200']
            elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_hw_version.lower() == 'v2' and '16' in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][1]['ku_dynamic_v2_16X16_after_fota_200']
            elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static' and get_hw_version.lower() == 'v2' and '16' in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][1]['ku_static_v2_16X16_after_fota_200']
            elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'dynamic' and get_hw_version.lower() == 'v2' and '16' in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][1]['ka_dynamic_v2_16X16_after_fota_200']
            elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'static' and get_hw_version.lower() == 'v2' and '16' in get_16x16_ecos_results()['Part_Number'] and not get_is_sau():
                self.version_to_install = get_params_file()['swu'][1]['ka_static_v2_16X16_after_fota_200']
            elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and get_is_sau():
                self.version_to_install = get_params_file()['swu'][1]['ku_dynamic_v2_8X8_sau_after_fota_200']
            elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and get_is_sau():
                self.version_to_install = get_params_file()['swu'][1]['ku_static_v2_8X8_sau_after_fota_200']
            elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'dynamic' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and get_is_sau():
                self.version_to_install = get_params_file()['swu'][1]['ka_dynamic_v2_8X8_sau_after_fota_200']
            elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'static' and get_hw_version.lower() == 'v2' and '16' not in get_16x16_ecos_results()['Part_Number'] and get_is_sau():
                self.version_to_install = get_params_file()['swu'][1]['ka_static_v2_8X8_sau_after_fota_200']

        return self.version_to_install

