from enum import Enum
from functools import cache

from .definition import LicenseDefinition
from .obligation_condition import ObligationCondition
from .obligation_trigger import ObligationTrigger
from .permission import Permission
from .terms import LicenseTerms
from .work_scope import WorkScope


class DatasetTerms(Enum):
    """
    Terms of well-known datasets, as they bear on model weights trained on them.

    Whether the terms of training data reach the weights trained on it is legally unsettled, so the terms are modelled
    without guessing: a restriction the terms place on the data alone, such as research or non-commercial use of the
    data, leaves the weights ``Permission.UNSPECIFIED``, to be confirmed with the rights holders, and so does every
    other point the terms leave open for the weights; ``Permission.PROHIBITED`` is kept for terms that address trained
    models themselves. What the terms state for the data is kept for the weights only where following it cannot harm
    the user: attribution follows a Creative Commons or BSD license of the annotations when the weights are
    redistributed. Combine the terms of every training dataset with the license of the weights in a
    `LicenseCombination`. Values are the ``LicenseRef-`` identifiers of the definitions. Each member cites its source,
    retrieved in December 2026 (archived captures of the official page where the site is offline).

    Attributes
    ----------
    COCO
        Microsoft COCO (https://cocodataset.org/#termsofuse): the annotations are licensed under CC BY 4.0 by the COCO
        Consortium; the consortium does not own the images, whose use "must abide by the Flickr Terms of Use", and
        many carry non-commercial Creative Commons licenses. Commercial use of weights trained on them is unspecified;
        attribution follows the annotations' CC BY 4.0 when the weights are redistributed.
    OBJECTS365
        Objects365 (https://www.objects365.org/download.html): "available for the academic purpose only"; the
        annotations are licensed under CC BY 4.0 by the Objects365 Consortium, and the images follow the Flickr Terms
        of Use and must not be distributed. Commercial and other non-research use of weights trained on it is
        unspecified; attribution follows the annotations' CC BY 4.0 when the weights are redistributed.
    ADE20K
        ADE20K and its SceneParse150 benchmark (https://ade20k.csail.mit.edu/terms/): researchers "shall use the
        Database only for non-commercial research and educational purposes" and may give access to it only to associates
        and colleagues who first agree to the terms; MIT does not own the images. The annotations are licensed under
        BSD 3-Clause by MIT CSAIL. Commercial and other non-research use of weights trained on it is unspecified;
        attribution follows the annotations' BSD 3-Clause when the weights are redistributed.
    CITYSCAPES
        Cityscapes (https://www.cityscapes-dataset.com/license/): "for non-commercial purposes such as academic
        research, teaching, scientific publications, or personal experimentation"; "you may not use the dataset or any
        derivative work for commercial purposes", where derivative works are "models trained on it" among others, which
        addresses trained models and permits distributing them. Any work using the dataset must include a reference to
        it.
    AI_CHALLENGER
        AI Challenger keypoint 2017 (https://challenger.ai/terms, archived 2018-08-11; the site is offline): the
        organiser owns the data; contestants "仅在科学研究或课堂教学等非商业性目的范围内使用基础数据" (use it only for
        non-commercial purposes such as research or teaching), and using results that incorporate the data requires a
        fee. Registration was required.
    CROWDPOSE
        CrowdPose (https://github.com/Jeff-sjtu/CrowdPose): no terms published, only a citation request; its images
        come from COCO, MPII and AI Challenger.
    MPII_HUMAN_POSE
        MPII Human Pose (https://www.mpi-inf.mpg.de/departments/computer-vision-and-machine-learning/software-and-datasets/mpii-human-pose-dataset/download):
        annotations under the Simplified BSD License, "freely available for research purposes"; "Commercial use is not
        allowed due to the fact that the authors do not have the copyright for the images themselves."
    JHMDB
        JHMDB and sub-JHMDB (http://jhmdb.is.tue.mpg.de, archived captures): no license found, download behind a
        sign-up; videos from HMDB51.
    HALPE
        Halpe-FullBody (https://github.com/Fang-Haoshu/Halpe-FullBody): no terms, only a citation request; images from
        HICO-DET and COCO.
    POSETRACK18
        PoseTrack 2018 (https://posetrack.net/about.php, archived 2020; the site is offline): released under
        CC BY-NC 4.0 by the PoseTrack team, download after registration.
    COCO_WHOLEBODY
        COCO-WholeBody (https://github.com/jin-s13/COCO-WholeBody): "ONLY for research and non-commercial use"; the
        annotations belong to SenseTime Research under a Creative Commons license whose text says CC BY 4.0 and whose
        link is CC BY-NC 4.0; images follow the Flickr Terms of Use.
    UBODY
        UBody (https://github.com/IDEA-Research/OSX and its data license document): "only for noncommercial research
        purposes"; annotations by IDEA under CC BY-NC-SA 4.0, video copyrights with their owners; download through a
        form. Whether ShareAlike reaches trained weights is unsettled and not imposed here.
    HUMAN_ART
        Human-Art (https://github.com/IDEA-Research/HumanArt): authorization "for non-commercial purposes" through a
        form, no private sharing; annotations by IDEA under CC BY-NC-SA 4.0.
    IBUG_300W
        300-W (https://ibug.doc.ic.ac.uk/resources/300-W/): "provided for research purposes only"; "Commercial use
        (i.e., use in training commercial algorithms) is not allowed", which addresses trained models.
    COFW
        Caltech Occluded Faces in the Wild (https://data.caltech.edu/records/bc0bf-nc666): CC BY 4.0 by
        Burgos-Artizzu, Perona and Dollár; the images are web images of unclear copyright.
    WFLW
        WFLW (https://wywu.github.io/projects/LAB/WFLW.html, archived): no dataset terms; its images come from
        WIDER FACE, published under CC BY-NC-ND.
    LAPA
        LaPa (https://github.com/jd-opensource/lapa-dataset): "freely available ... for non-commercial purposes such as
        academic research, teaching, scientific publications, or personal experimentation".
    INTERHAND2_6M
        InterHand2.6M (https://github.com/facebookresearch/InterHand2.6M): CC BY-NC 4.0 by Meta Platforms.
    ONEHAND10K
        OneHand10K (https://www.yangangwang.com/papers/WANG-MCC-2018-10.html): "ONLY for research and non-commercial
        use. Any commercial use is not allowed"; distribution outside the research group needs written permission.
    FREIHAND
        FreiHAND (https://lmb.informatik.uni-freiburg.de/resources/datasets/FreihandDataset.en.html): "provided for
        research purposes only"; "Any commercial use is prohibited."
    RENDERED_HAND_POSE
        Rendered Hand Pose (https://lmb.informatik.uni-freiburg.de/resources/datasets/RenderedHandposeDataset.en.html):
        the same terms as FreiHAND.
    AP_10K
        AP-10K (https://github.com/AlexTheBad/AP-10K): "The dataset follows CC-BY-4.0 license"; image copyrights are
        unclear.
    APT_36K
        APT-36K (https://github.com/pandorgan/APT-36K): "This project is under MIT licence", without saying whether it
        covers the frames, which come from online videos.
    IMAGENET_1K
        ImageNet-1K (https://image-net.org/download.php, archived 2024): the researcher "shall use the Database only for
        non-commercial research and educational purposes" and may give access to it only to research associates and
        colleagues who first agree to the terms; ImageNet does not own the images. Commercial and other non-research
        use and redistribution of weights trained on it are unspecified. It also reaches weights through backbones
        pre-trained on it that the weights were initialized from.
    IMAGENET_21K
        ImageNet-21K, the full ImageNet of about 21,000 classes (https://image-net.org/download.php, archived 2024):
        the same Terms of Access as ImageNet-1K, so the same terms bear on the weights. It reaches weights mostly
        through backbones pre-trained on it, such as ViT and ConvNeXt checkpoints.
    MSMT17
        MSMT17 (http://www.pkuvmc.com/agreement/RELEASE_AGREEMENT-MSMT17.pdf, archived 2022-05-20): the dataset "will be
        used for the purpose of scientific researches only", "will not be used for any commercial purpose in any form"
        and "will not be further distributed". Commercial and other non-research use and redistribution of weights
        trained on it are unspecified.
    HUMAN36M
        Human3.6M (http://vision.imar.ro/human3.6m/eula.php): free licenses "limited to academic use only"; the
        dataset may not be transferred; commercial licenses on request.
    AMASS
        AMASS (https://amass.is.tue.mpg.de/license.html): non-commercial research, education and artistic use only;
        "This license also prohibits the use of the Dataset to train methods/algorithms/neural networks/etc. for
        commercial use of any kind", which addresses trained models.
    INSTAVARIETY
        InstaVariety (https://github.com/akanazawa/human_dynamics/blob/master/doc/insta_variety.md): no data terms,
        only a citation request; videos from Instagram.
    """

    COCO = "LicenseRef-COCO-Terms-of-Use"
    OBJECTS365 = "LicenseRef-Objects365-License"
    ADE20K = "LicenseRef-ADE20K-Terms-of-Use"
    CITYSCAPES = "LicenseRef-Cityscapes-License"
    AI_CHALLENGER = "LicenseRef-AI-Challenger-Terms"
    CROWDPOSE = "LicenseRef-CrowdPose-Terms"
    MPII_HUMAN_POSE = "LicenseRef-MPII-Human-Pose-Terms"
    JHMDB = "LicenseRef-JHMDB-Terms"
    HALPE = "LicenseRef-Halpe-FullBody-Terms"
    POSETRACK18 = "LicenseRef-PoseTrack18-Terms"
    COCO_WHOLEBODY = "LicenseRef-COCO-WholeBody-Terms"
    UBODY = "LicenseRef-UBody-Terms"
    HUMAN_ART = "LicenseRef-Human-Art-Terms"
    IBUG_300W = "LicenseRef-300W-Terms"
    COFW = "LicenseRef-COFW-Terms"
    WFLW = "LicenseRef-WFLW-Terms"
    LAPA = "LicenseRef-LaPa-Terms"
    INTERHAND2_6M = "LicenseRef-InterHand2.6M-Terms"
    ONEHAND10K = "LicenseRef-OneHand10K-Terms"
    FREIHAND = "LicenseRef-FreiHAND-Terms"
    RENDERED_HAND_POSE = "LicenseRef-RHD-Terms"
    AP_10K = "LicenseRef-AP-10K-Terms"
    APT_36K = "LicenseRef-APT-36K-Terms"
    IMAGENET_1K = "LicenseRef-ImageNet-Terms-of-Access"
    IMAGENET_21K = "LicenseRef-ImageNet-21K-Terms-of-Access"
    MSMT17 = "LicenseRef-MSMT17-Terms"
    HUMAN36M = "LicenseRef-Human3.6M-Terms"
    AMASS = "LicenseRef-AMASS-License"
    INSTAVARIETY = "LicenseRef-InstaVariety-Terms"

    @property
    def definition(self) -> LicenseDefinition:
        """
        The terms of the dataset as a license of the weights trained on it.

        Returns
        -------
        LicenseDefinition
            Definition whose identifier is the value of this member, built once and shared.
        """
        return _definition(self)

    @property
    def alternatives(self) -> tuple[frozenset[LicenseDefinition], ...]:
        """
        Every way the licensing can be complied with, so that a member is a `LicenseExpression` itself.

        Returns
        -------
        tuple[frozenset[LicenseDefinition], ...]
            The definition of this member alone.
        """
        return self.definition.alternatives


_ATTRIBUTION_ON_REDISTRIBUTION: ObligationCondition = ObligationCondition(
    trigger=ObligationTrigger.REDISTRIBUTION, scope=WorkScope.ANY_FORM
)
_ATTRIBUTION_ON_ANY_USE: ObligationCondition = ObligationCondition(
    trigger=ObligationTrigger.ANY_USE, scope=WorkScope.ANY_FORM
)


def _trained_weights_definition(
    dataset: DatasetTerms,
    *,
    title: str,
    short_title: str,
    url: str,
    commercial_use: Permission,
    non_research_use: Permission,
    attribution: ObligationCondition | None,
    redistribution: Permission = Permission.ALLOWED,
) -> LicenseDefinition:
    return LicenseDefinition(
        title=title,
        short_title=short_title,
        identifier=dataset.value,
        url=url,
        terms=LicenseTerms(
            commercial_use=commercial_use,
            non_research_use=non_research_use,
            ai_training=Permission.ALLOWED,
            modification=Permission.ALLOWED,
            redistribution=redistribution,
            modified_redistribution=redistribution,
            network_service=Permission.ALLOWED,
            attribution=attribution,
            modification_notice=None,
            source_disclosure=None,
            downstream_terms=None,
            share_alike=None,
        ),
    )


@cache
def _definition(dataset: DatasetTerms) -> LicenseDefinition:
    match dataset:
        case DatasetTerms.COCO:
            return _trained_weights_definition(
                dataset,
                title="COCO Terms of Use, as they bear on weights trained on COCO",
                short_title="COCO terms",
                url="https://cocodataset.org/#termsofuse",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.ALLOWED,
                attribution=_ATTRIBUTION_ON_REDISTRIBUTION,
            )
        case DatasetTerms.OBJECTS365:
            return _trained_weights_definition(
                dataset,
                title="Objects365 license, as it bears on weights trained on Objects365",
                short_title="Objects365 terms",
                url="https://www.objects365.org/download.html",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=_ATTRIBUTION_ON_REDISTRIBUTION,
            )
        case DatasetTerms.ADE20K:
            return _trained_weights_definition(
                dataset,
                title="ADE20K Terms of Use, as they bear on weights trained on ADE20K",
                short_title="ADE20K terms",
                url="https://ade20k.csail.mit.edu/terms/",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=_ATTRIBUTION_ON_REDISTRIBUTION,
            )
        case DatasetTerms.CITYSCAPES:
            return _trained_weights_definition(
                dataset,
                title="Cityscapes license, as it bears on weights trained on Cityscapes",
                short_title="Cityscapes terms",
                url="https://www.cityscapes-dataset.com/license/",
                commercial_use=Permission.PROHIBITED,
                non_research_use=Permission.ALLOWED,
                attribution=_ATTRIBUTION_ON_ANY_USE,
            )
        case DatasetTerms.AI_CHALLENGER:
            return _trained_weights_definition(
                dataset,
                title="AI Challenger terms, as they bear on weights trained on AI Challenger",
                short_title="AI Challenger terms",
                url="https://challenger.ai/terms",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
        case DatasetTerms.CROWDPOSE:
            return _trained_weights_definition(
                dataset,
                title="CrowdPose terms, as they bear on weights trained on CrowdPose",
                short_title="CrowdPose terms",
                url="https://github.com/Jeff-sjtu/CrowdPose",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
        case DatasetTerms.MPII_HUMAN_POSE:
            return _trained_weights_definition(
                dataset,
                title="MPII Human Pose terms, as they bear on weights trained on MPII Human Pose",
                short_title="MPII Human Pose terms",
                url="https://www.mpi-inf.mpg.de/departments/computer-vision-and-machine-learning/software-and-datasets/mpii-human-pose-dataset/download",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=_ATTRIBUTION_ON_REDISTRIBUTION,
            )
        case DatasetTerms.JHMDB:
            return _trained_weights_definition(
                dataset,
                title="JHMDB terms, as they bear on weights trained on JHMDB",
                short_title="JHMDB terms",
                url="http://jhmdb.is.tue.mpg.de",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
        case DatasetTerms.HALPE:
            return _trained_weights_definition(
                dataset,
                title="Halpe-FullBody terms, as they bear on weights trained on Halpe-FullBody",
                short_title="Halpe-FullBody terms",
                url="https://github.com/Fang-Haoshu/Halpe-FullBody",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
        case DatasetTerms.POSETRACK18:
            return _trained_weights_definition(
                dataset,
                title="PoseTrack 2018 terms, as they bear on weights trained on PoseTrack 2018",
                short_title="PoseTrack 2018 terms",
                url="https://posetrack.net/about.php",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=_ATTRIBUTION_ON_REDISTRIBUTION,
            )
        case DatasetTerms.COCO_WHOLEBODY:
            return _trained_weights_definition(
                dataset,
                title="COCO-WholeBody terms, as they bear on weights trained on COCO-WholeBody",
                short_title="COCO-WholeBody terms",
                url="https://github.com/jin-s13/COCO-WholeBody",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=_ATTRIBUTION_ON_REDISTRIBUTION,
            )
        case DatasetTerms.UBODY:
            return _trained_weights_definition(
                dataset,
                title="UBody terms, as they bear on weights trained on UBody",
                short_title="UBody terms",
                url="https://github.com/IDEA-Research/OSX",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=_ATTRIBUTION_ON_REDISTRIBUTION,
            )
        case DatasetTerms.HUMAN_ART:
            return _trained_weights_definition(
                dataset,
                title="Human-Art terms, as they bear on weights trained on Human-Art",
                short_title="Human-Art terms",
                url="https://github.com/IDEA-Research/HumanArt",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=_ATTRIBUTION_ON_REDISTRIBUTION,
            )
        case DatasetTerms.IBUG_300W:
            return _trained_weights_definition(
                dataset,
                title="300-W terms, as they bear on weights trained on 300-W",
                short_title="300-W terms",
                url="https://ibug.doc.ic.ac.uk/resources/300-W/",
                commercial_use=Permission.PROHIBITED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
        case DatasetTerms.COFW:
            return _trained_weights_definition(
                dataset,
                title="COFW terms, as they bear on weights trained on COFW",
                short_title="COFW terms",
                url="https://data.caltech.edu/records/bc0bf-nc666",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.ALLOWED,
                attribution=_ATTRIBUTION_ON_REDISTRIBUTION,
            )
        case DatasetTerms.WFLW:
            return _trained_weights_definition(
                dataset,
                title="WFLW terms, as they bear on weights trained on WFLW",
                short_title="WFLW terms",
                url="https://wywu.github.io/projects/LAB/WFLW.html",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
        case DatasetTerms.LAPA:
            return _trained_weights_definition(
                dataset,
                title="LaPa terms, as they bear on weights trained on LaPa",
                short_title="LaPa terms",
                url="https://github.com/jd-opensource/lapa-dataset",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
        case DatasetTerms.INTERHAND2_6M:
            return _trained_weights_definition(
                dataset,
                title="InterHand2.6M terms, as they bear on weights trained on InterHand2.6M",
                short_title="InterHand2.6M terms",
                url="https://github.com/facebookresearch/InterHand2.6M",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=_ATTRIBUTION_ON_REDISTRIBUTION,
            )
        case DatasetTerms.ONEHAND10K:
            return _trained_weights_definition(
                dataset,
                title="OneHand10K terms, as they bear on weights trained on OneHand10K",
                short_title="OneHand10K terms",
                url="https://www.yangangwang.com/papers/WANG-MCC-2018-10.html",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
        case DatasetTerms.FREIHAND:
            return _trained_weights_definition(
                dataset,
                title="FreiHAND terms, as they bear on weights trained on FreiHAND",
                short_title="FreiHAND terms",
                url="https://lmb.informatik.uni-freiburg.de/resources/datasets/FreihandDataset.en.html",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
        case DatasetTerms.RENDERED_HAND_POSE:
            return _trained_weights_definition(
                dataset,
                title="Rendered Hand Pose terms, as they bear on weights trained on Rendered Hand Pose",
                short_title="Rendered Hand Pose terms",
                url="https://lmb.informatik.uni-freiburg.de/resources/datasets/RenderedHandposeDataset.en.html",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
        case DatasetTerms.AP_10K:
            return _trained_weights_definition(
                dataset,
                title="AP-10K terms, as they bear on weights trained on AP-10K",
                short_title="AP-10K terms",
                url="https://github.com/AlexTheBad/AP-10K",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.ALLOWED,
                attribution=_ATTRIBUTION_ON_REDISTRIBUTION,
            )
        case DatasetTerms.APT_36K:
            return _trained_weights_definition(
                dataset,
                title="APT-36K terms, as they bear on weights trained on APT-36K",
                short_title="APT-36K terms",
                url="https://github.com/pandorgan/APT-36K",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
        case DatasetTerms.IMAGENET_1K:
            return _trained_weights_definition(
                dataset,
                title="ImageNet-1K terms, as they bear on weights trained on ImageNet-1K",
                short_title="ImageNet-1K terms",
                url="https://image-net.org/download.php",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
                redistribution=Permission.UNSPECIFIED,
            )
        case DatasetTerms.IMAGENET_21K:
            return _trained_weights_definition(
                dataset,
                title="ImageNet-21K terms, as they bear on weights trained on ImageNet-21K",
                short_title="ImageNet-21K terms",
                url="https://image-net.org/download.php",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
                redistribution=Permission.UNSPECIFIED,
            )
        case DatasetTerms.MSMT17:
            return _trained_weights_definition(
                dataset,
                title="MSMT17 terms, as they bear on weights trained on MSMT17",
                short_title="MSMT17 terms",
                url="http://www.pkuvmc.com/agreement/RELEASE_AGREEMENT-MSMT17.pdf",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
                redistribution=Permission.UNSPECIFIED,
            )
        case DatasetTerms.HUMAN36M:
            return _trained_weights_definition(
                dataset,
                title="Human3.6M terms, as they bear on weights trained on Human3.6M",
                short_title="Human3.6M terms",
                url="http://vision.imar.ro/human3.6m/eula.php",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
        case DatasetTerms.AMASS:
            return _trained_weights_definition(
                dataset,
                title="AMASS terms, as they bear on weights trained on AMASS",
                short_title="AMASS terms",
                url="https://amass.is.tue.mpg.de/license.html",
                commercial_use=Permission.PROHIBITED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
        case DatasetTerms.INSTAVARIETY:
            return _trained_weights_definition(
                dataset,
                title="InstaVariety terms, as they bear on weights trained on InstaVariety",
                short_title="InstaVariety terms",
                url="https://github.com/akanazawa/human_dynamics/blob/master/doc/insta_variety.md",
                commercial_use=Permission.UNSPECIFIED,
                non_research_use=Permission.UNSPECIFIED,
                attribution=None,
            )
